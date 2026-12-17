from __future__ import annotations

from datetime import datetime
from html import escape

import streamlit as st

from modules.browser_history import (
    clear_browser_history,
    delete_browser_entry,
    get_browser_history,
    sync_browser_history,
)
from modules.i18n import tr
from modules.ui import render_brand


def _group_by_date(
    entries: list[dict[str, object]],
) -> list[tuple[str, list[dict[str, object]]]]:
    groups: list[tuple[str, list[dict[str, object]]]] = []
    current_label: str | None = None
    for entry in entries:
        ts = entry.get("ts")
        if isinstance(ts, (int, float)) and ts > 0:
            label = datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
        else:
            label = tr("history_undated")
        if label != current_label:
            groups.append((label, []))
            current_label = label
        groups[-1][1].append(entry)
    return groups


def main() -> None:
    sync_browser_history()
    render_brand(tr("history_brand"))

    st.markdown(
        f'<h1 class="page-title">{tr("history_title")}</h1>',
        unsafe_allow_html=True,
    )

    entries = get_browser_history()
    if not entries:
        st.info(tr("history_empty"))
    else:
        st.caption(tr("history_count", count=len(entries)))
        for date_label, day_entries in _group_by_date(entries):
            st.markdown(f"#### {date_label}")
            for entry in day_entries:
                ts = entry.get("ts")
                time_label = (
                    datetime.fromtimestamp(ts).strftime("%H:%M")
                    if isinstance(ts, (int, float)) and ts > 0
                    else ""
                )
                role_label = tr(
                    "history_you" if entry["role"] == "user" else "history_assistant"
                )
                text_col, del_col = st.columns([11, 1])
                with text_col:
                    st.markdown(
                        f'<div class="history-entry history-{entry["role"]}">'
                        f'<span class="history-meta">{escape(role_label)}'
                        f'{" · " + escape(time_label) if time_label else ""}</span>'
                        f'<span class="history-text">{escape(entry["content"])}</span>'
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                mid = entry.get("mid")
                with del_col:
                    if mid and st.button(
                        "✕",
                        key=f"history_del_{mid}",
                        help=tr("history_delete_one"),
                    ):
                        delete_browser_entry(str(mid))
                        st.session_state["history_notice"] = tr("history_deleted_one")
                        st.rerun()

    st.caption(tr("history_storage_note"))

    if entries:
        lines = []
        for date_label, day_entries in _group_by_date(entries):
            lines.append(f"## {date_label}")
            for entry in day_entries:
                ts = entry.get("ts")
                time_label = (
                    datetime.fromtimestamp(ts).strftime("%H:%M")
                    if isinstance(ts, (int, float)) and ts > 0
                    else ""
                )
                role_label = tr(
                    "history_you" if entry["role"] == "user" else "history_assistant"
                )
                prefix = f"[{time_label}] " if time_label else ""
                lines.append(f"{prefix}{role_label}: {entry['content']}")
            lines.append("")
        st.download_button(
            tr("history_export"),
            data=chr(10).join(lines),
            file_name="dyadlink_history.txt",
            mime="text/plain",
            key="history_export_button",
        )

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    if not st.session_state.get("history_confirm_clear"):
        if st.button(
            tr("history_clear"),
            key="history_clear_button",
            disabled=not entries,
        ):
            st.session_state["history_confirm_clear"] = True
            st.rerun()
    else:
        st.warning(tr("history_clear_confirm"))
        confirm_col, cancel_col = st.columns(2)
        with confirm_col:
            if st.button(tr("history_clear_yes"), key="history_clear_yes", type="primary"):
                clear_browser_history()
                st.session_state.pop("history_confirm_clear", None)
                st.session_state["history_notice"] = tr("history_cleared")
                st.rerun()
        with cancel_col:
            if st.button(tr("history_clear_no"), key="history_clear_no"):
                st.session_state.pop("history_confirm_clear", None)
                st.rerun()
    notice = st.session_state.pop("history_notice", None)
    if notice:
        st.success(notice)


if __name__ == "__main__":
    main()
