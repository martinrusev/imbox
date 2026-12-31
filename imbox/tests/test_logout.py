import imaplib
from unittest.mock import Mock, call

import pytest

from imbox.imbox import Imbox


@pytest.fixture
def mailbox():
    box = object.__new__(Imbox)
    box.hostname = "imap.example.org"
    box.username = "reader"
    box.vendor = None
    box.connection = Mock(state="SELECTED")
    return box


def test_failed_select_preserves_server_error_and_logs_out(mailbox):
    def reject_folder(folder):
        mailbox.connection.state = "AUTH"
        return "NO", [b"[NONEXISTENT] No such folder"]

    mailbox.connection.select.side_effect = reject_folder
    with pytest.raises(imaplib.IMAP4.error, match="No such folder"):
        with mailbox:
            mailbox.messages(folder="Missing")

    assert mailbox.connection.method_calls == [call.select("Missing"), call.logout()]


def test_logout_closes_selected_mailbox_first(mailbox):
    mailbox.logout()
    assert mailbox.connection.method_calls == [call.close(), call.logout()]
