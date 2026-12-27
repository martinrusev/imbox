from unittest.mock import patch

import pytest

from imbox import Imbox
from imbox.settings import Config


@pytest.mark.parametrize("ssl", [True, False])
def test_connection_timeout(ssl):
    config = Config("user", "password", "imap.example.org", ssl, "None", False, timeout=2.5)
    with patch("imbox.imap.IMAP4_SSL") as secure, patch("imbox.imap.IMAP4") as plain:
        Imbox(config)

    client = secure if ssl else plain
    assert client.call_args.kwargs["timeout"] == 2.5
