"""Interaction helpers that apply the VectorLab UX rules inside Streamlit.

  confirm_destructive()  named confirmation dialog (surfaces): entity in the title, destructive verb on the
                         confirm button, a safe "keep" button first, Escape dismisses.
  field_error()          blameless inline error that leads with the fix (forms, errors).
  form_shim()            one small script: clears a field error as soon as that field is focused, and
                         scrolls to the first error after a submit.
  technical_error()      plain-language failure message with the raw details one click away.
  draft_value()/save_draft()/discard_drafts()
                         non-sensitive form drafts survive a refresh (defaults). Passwords and
                         credentials embedded in URLs are never stored.
"""
import re
from typing import Callable, Optional
from urllib.parse import urlsplit, urlunsplit

import streamlit as st
import streamlit.components.v1 as components

from components.icons import render_field_error


# ---------------------------------------------------------------------------
# Destructive confirmation (surfaces)
# ---------------------------------------------------------------------------
_OPEN = "_confirm_open"

_FOCUS_KEEP = """
<script>
(function () {
  const sel = %(sel)r;
  const focusKeep = function () {
    const b = window.parent.document.querySelector(sel);
    if (b) b.focus();
  };
  setTimeout(focusKeep, 60);
  setTimeout(focusKeep, 250);
})();
</script>
"""


def confirm_destructive(
    label: str,
    *,
    key: str,
    title: str,
    body: str,
    confirm_label: str,
    on_confirm: Callable[[], None],
    keep_label: str = "Keep as is",
    disabled: bool = False,
    use_container_width: bool = True,
) -> None:
    """Render a trigger button. Clicking it opens a dialog that names the exact entity.

    The safe button comes first in the DOM, so it is the first focusable control; Escape, the close
    control or a click outside dismisses the dialog without running the action. The open state lives
    in session state, so a rerun caused by another component (a map, for example) can't close it.
    """
    if st.button(label, key=f"{key}__open", disabled=disabled, use_container_width=use_container_width):
        st.session_state[_OPEN] = key

    if st.session_state.get(_OPEN) != key:
        return

    def _close() -> None:
        st.session_state[_OPEN] = None

    @st.dialog(title, on_dismiss=_close)
    def _dialog() -> None:
        st.markdown(body)
        keep_col, go_col = st.columns(2)
        with keep_col:
            if st.button(keep_label, key=f"{key}__keep", use_container_width=True):
                _close()
                st.rerun()
        with go_col:
            if st.button(confirm_label, key=f"{key}__danger", use_container_width=True):
                _close()
                on_confirm()
                st.rerun()
        # the safe button is the default focus, so Enter can never confirm by accident
        components.html(_FOCUS_KEEP % {"sel": f".st-key-{key}__keep button"}, height=0)

    _dialog()


# ---------------------------------------------------------------------------
# Technical failures: plain-language message first, details one click away (errors)
# ---------------------------------------------------------------------------
def technical_error(message: str, details: str, *, level: str = "error") -> None:
    """Show a blameless message that says what happened and how to recover; keep raw details copyable."""
    getattr(st, level)(message)
    with st.expander("Error details"):
        st.caption("Copy these details when you contact support.")
        st.code(details, language=None)


# ---------------------------------------------------------------------------
# Forms: blameless inline errors, clear on focus, scroll to the first error
# ---------------------------------------------------------------------------
def field_error(message: Optional[str]) -> bool:
    """Show an inline error in the slot right under the field. Returns True when an error was shown."""
    if not message:
        return False
    st.markdown(render_field_error(message), unsafe_allow_html=True)
    return True


def touch(field_key: str) -> None:
    """on_change callback: Streamlit commits a text field when it loses focus, so this is blur-first validation."""
    st.session_state.setdefault("_touched", set()).add(field_key)


def is_touched(field_key: str) -> bool:
    return field_key in st.session_state.get("_touched", set())


def touch_all(field_keys) -> None:
    st.session_state.setdefault("_touched", set()).update(field_keys)


_SHIM = """
<script>
(function () {
  const parentWin = window.parent;
  const doc = parentWin.document;
  /* The listener is injected as a script of the parent page. Code created inside this iframe would stop
     working as soon as Streamlit replaces the iframe on the next rerun. */
  if (!doc.getElementById('vl-form-shim')) {
    const s = doc.createElement('script');
    s.id = 'vl-form-shim';
    s.textContent = [
      "document.addEventListener('focusin', function (e) {",
      "  if (window.__vlProgrammaticFocus) return;",
      "  var box = e.target.closest && e.target.closest('[data-testid=\\"stElementContainer\\"]');",
      "  var next = box && box.nextElementSibling;",
      "  if (next && next.querySelector('.field-error')) next.style.display = 'none';",
      "});"
    ].join(' ');
    doc.head.appendChild(s);
  }
  if (%(scroll)s) {
    const first = doc.querySelector('.field-error');
    if (first && first.offsetParent !== null) {
      first.scrollIntoView({block: 'center'});
      const prev = first.closest('[data-testid="stElementContainer"]').previousElementSibling;
      const input = prev && prev.querySelector('input, textarea');
      if (input) {
        parentWin.__vlProgrammaticFocus = true;
        input.focus({preventScroll: true});
        parentWin.setTimeout(function () { parentWin.__vlProgrammaticFocus = false; }, 250);
      }
    }
  }
})();
</script>
"""


def form_shim(scroll_to_first_error: bool = False) -> None:
    """Inject the shim. Pass True on the rerun that follows a submit with errors."""
    components.html(_SHIM % {"scroll": "true" if scroll_to_first_error else "false"}, height=0)


# ---------------------------------------------------------------------------
# Validators: lead with the fix, never blame
# ---------------------------------------------------------------------------
_IPV4 = re.compile(r"^(25[0-5]|2[0-4]\d|1?\d?\d)(\.(25[0-5]|2[0-4]\d|1?\d?\d)){3}$")
_HOST = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?(\.[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*$")


def check_required(value: str, hint: str) -> Optional[str]:
    return None if (value or "").strip() else hint


def check_host(value: str) -> Optional[str]:
    v = (value or "").strip()
    if not v:
        return "Enter an IP address like 192.168.1.120."
    if _IPV4.match(v):
        return None
    if re.fullmatch(r"[\d.]+", v):  # looks like an IP address but is not a valid one (for example 192.168.4.999)
        return "Enter an IP address like 192.168.1.120. Each part must be a number from 0 to 255."
    if _HOST.match(v):
        return None
    return "Enter an IP address like 192.168.1.120, or a host name like camera.local."


def check_port(value: str) -> Optional[str]:
    v = (value or "").strip()
    if v.isdigit() and 0 <= int(v) <= 65535:
        return None
    return "Enter a port between 0 and 65535, for example 554."


def check_stream_url(value: str) -> Optional[str]:
    v = (value or "").strip()
    if v.isdigit() and len(v) <= 2:  # webcam device index
        return None
    if re.match(r"^(rtsp|rtsps|http|https)://[^\s/]+", v):
        return None
    return "Enter a stream link like rtsp://192.168.1.120:554/stream1, or 0 for a built-in webcam."


def check_camera_id(value: str) -> Optional[str]:
    v = (value or "").strip()
    if re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]{1,31}$", v):
        return None
    return "Enter 2 to 32 letters, numbers, dots, dashes or underscores, for example CAM-J2."


# ---------------------------------------------------------------------------
# Credentials never reach the screen or storage
# ---------------------------------------------------------------------------
def mask_url(url: str) -> str:
    """rtsp://user:secret@host/path -> rtsp://user:****@host/path"""
    try:
        parts = urlsplit(url)
        if parts.password:
            netloc = f"{parts.username}:****@{parts.hostname}" + (f":{parts.port}" if parts.port else "")
            return urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))
    except ValueError:
        pass
    return url


def strip_credentials(url: str) -> str:
    """Drop user:password@ from a URL so it can be kept as a draft."""
    try:
        parts = urlsplit(url)
        if parts.username or parts.password:
            netloc = parts.hostname or ""
            if parts.port:
                netloc += f":{parts.port}"
            return urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))
    except ValueError:
        pass
    return url


# ---------------------------------------------------------------------------
# Drafts (defaults): survive a refresh through the URL; never store secrets
# ---------------------------------------------------------------------------
_PREFIX = "d_"


def draft_value(name: str, default: str) -> str:
    return st.query_params.get(f"{_PREFIX}{name}", default)


def save_draft(name: str, widget_key: str, *, is_url: bool = False) -> None:
    """on_change callback body. Call through a lambda or functools.partial."""
    value = st.session_state.get(widget_key)
    if value is None:
        return
    value = str(value)
    if is_url:
        value = strip_credentials(value)
    st.query_params[f"{_PREFIX}{name}"] = value


def has_drafts() -> bool:
    return any(k.startswith(_PREFIX) for k in st.query_params.keys())


def discard_drafts(field_keys=()) -> None:
    """Remove stored drafts and reset the given widget keys so the form returns to its defaults."""
    for k in [k for k in st.query_params.keys() if k.startswith(_PREFIX)]:
        del st.query_params[k]
    for k in field_keys:
        st.session_state.pop(k, None)
