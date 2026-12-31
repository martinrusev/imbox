import imaplib
from unittest.mock import Mock

import pytest

from imbox.messages import Messages


def messages_with_fetch(status, data):
    connection = Mock()
    connection.uid.side_effect = [("OK", [b"42"]), (status, data)]
    return Messages(connection, parser_policy=None)


@pytest.mark.parametrize("before, after", [(False, False), (True, False), (False, True), (True, True)])
def test_fetch_ignores_unsolicited_flag_updates(before, after):
    update = b"2 (FLAGS (\\Deleted))"
    body = b"Subject: Expected\r\n\r\nhello"
    data = [(b"3 (UID 42 BODY[] {%d}" % len(body), body), b" FLAGS (\\Seen))"]
    if before:
        data.insert(0, update)
    if after:
        data.append(update)

    messages = messages_with_fetch("OK", data)
    uid, message = messages[0]

    assert uid == b"42"
    assert message.uid == 42
    assert message.parsed.subject == "Expected"
    assert message.flags == [b"\\Seen"]
    messages.connection.uid.assert_called_with("fetch", b"42", "(BODY.PEEK[] FLAGS)")


@pytest.mark.parametrize("data", [[None], [], [b"2 (FLAGS (\\Deleted))"]])
def test_message_disappears_between_search_and_fetch(data):
    messages = messages_with_fetch("OK", data)
    with pytest.raises(imaplib.IMAP4.error, match="42"):
        list(messages)


def test_failed_fetch_preserves_server_error():
    messages = messages_with_fetch("NO", [b"message unavailable"])
    with pytest.raises(imaplib.IMAP4.error, match="message unavailable"):
        messages[0]


@pytest.mark.parametrize("data", [[], [None]])
def test_failed_fetch_without_server_detail_identifies_uid(data):
    messages = messages_with_fetch("NO", data)
    with pytest.raises(imaplib.IMAP4.error, match="42"):
        messages[0]


def test_incomplete_fetch_does_not_read_past_the_response():
    messages = messages_with_fetch("OK", [(b"3 (UID 42 BODY[] {0}", b"")])
    with pytest.raises(imaplib.IMAP4.error, match="42"):
        messages[0]
