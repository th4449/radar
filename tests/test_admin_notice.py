"""The email that tells administrators a person has applied to review. Written before the code.

Asked for by the owner on November 30, 2026, after a person signed in to apply and the owner
heard nothing: the radar told no administrator anything.

No test here sends anything. A stand-in answers the way the provider's batch address answers.
Every address is made up.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import httpx
import pytest

from pipeline import admin_notice
from pipeline.admin_notice import Admin, Notifier, NotSent, notifier_from_env, render
from pipeline.config import load_email

KEY = "re_test_key_value"
SETTINGS = load_email().model_copy(
    update={"site_url": "https://radar.example.org", "from_address": "alerts@radar.example.org"}
)
ADMINS = [Admin("a1", "first@example.org"), Admin("a2", "second@example.org")]
WORKFLOW = Path(__file__).parents[1] / ".github" / "workflows" / "admin-notice.yml"


class Provider:
    def __init__(self, status: int = 200, short: bool = False) -> None:
        self.requests: list[httpx.Request] = []
        self.status, self.short = status, short

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if self.status != 200:
            return httpx.Response(self.status, json={"name": "validation_error", "message": "no"})
        sent = json.loads(request.content)
        return httpx.Response(
            200, json={"data": [{"id": str(i)} for i in range(len(sent) - self.short)]}
        )


def notifier(provider: Provider) -> Notifier:
    return Notifier(KEY, SETTINGS, transport=httpx.MockTransport(provider))


# --- the words ----------------------------------------------------------------------------------


def test_one_application_is_told_plainly_with_the_way_to_the_desk():
    subject, text = render(1, SETTINGS)
    assert subject == "A person applied to review for the radar"
    assert text.startswith(
        "A person has applied to review for the Data Center Early Warning Radar."
    )
    assert "https://radar.example.org/review/admin/" in text
    assert "This email names nobody. The desk shows who applied." in text


def test_several_applications_are_counted():
    subject, text = render(3, SETTINGS)
    assert subject == "3 people applied to review for the radar"
    assert text.startswith("3 people have applied to review")


def test_the_email_names_no_one_and_uses_no_word_the_owner_ruled_out():
    _, text = render(2, SETTINGS)
    assert "@" not in text
    assert not re.search("confirm", text, re.I)


# --- the locks ----------------------------------------------------------------------------------


def test_nothing_is_sent_until_the_owner_turns_the_notice_on():
    with pytest.raises(NotSent, match="RADAR_ADMIN_NOTICE_LIVE"):
        notifier_from_env(SETTINGS, {"RESEND_API_KEY": KEY})
    # The switch for subscribers' alerts is not this switch.
    with pytest.raises(NotSent, match="RADAR_ADMIN_NOTICE_LIVE"):
        notifier_from_env(SETTINGS, {"RESEND_API_KEY": KEY, "RADAR_EMAIL_LIVE": "true"})
    with pytest.raises(NotSent, match="RESEND_API_KEY"):
        notifier_from_env(SETTINGS, {"RADAR_ADMIN_NOTICE_LIVE": "true"})
    with pytest.raises(NotSent, match="from_address"):
        notifier_from_env(
            SETTINGS.model_copy(update={"from_address": None}),
            {"RADAR_ADMIN_NOTICE_LIVE": "true", "RESEND_API_KEY": KEY},
        )
    ready = notifier_from_env(SETTINGS, {"RADAR_ADMIN_NOTICE_LIVE": "true", "RESEND_API_KEY": KEY})
    assert isinstance(ready, Notifier) and KEY not in repr(ready)


# --- handing it to the provider -----------------------------------------------------------------


def test_each_administrator_gets_an_email_of_their_own_in_one_request():
    provider = Provider()
    notifier(provider).send(ADMINS, "Subject", "Text", "radar-admin-notice-x")
    (request,) = provider.requests
    assert str(request.url) == "https://api.resend.com/emails/batch"
    assert request.headers["Idempotency-Key"] == "radar-admin-notice-x"
    sent = json.loads(request.content)
    assert [m["to"] for m in sent] == [["first@example.org"], ["second@example.org"]]
    assert {m["from"] for m in sent} == {f"{SETTINGS.organization} <alerts@radar.example.org>"}
    assert {(m["subject"], m["text"]) for m in sent} == {("Subject", "Text")}


def test_a_refusal_or_a_short_answer_is_an_error_that_names_no_address():
    for provider in (Provider(status=422), Provider(short=True)):
        with pytest.raises(NotSent) as caught:
            notifier(provider).send(ADMINS, "Subject", "Text", "k")
        assert "@" not in str(caught.value) and KEY not in str(caught.value)


def test_nobody_to_tell_is_an_error_and_nothing_is_asked_of_the_provider():
    provider = Provider()
    with pytest.raises(NotSent, match="no administrator"):
        notifier(provider).send([], "Subject", "Text", "k")
    assert provider.requests == []


# --- the command and its workflow ---------------------------------------------------------------


def test_the_command_needs_a_database_and_refuses_to_send_with_a_lock_open(monkeypatch, capsys):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert admin_notice.main([]) == 2
    monkeypatch.setenv("DATABASE_URL", "postgresql://nowhere.invalid/none")
    monkeypatch.delenv("RADAR_ADMIN_NOTICE_LIVE", raising=False)
    assert admin_notice.main(["--send"]) == 2
    assert "not sent" in capsys.readouterr().err


def test_the_workflow_runs_each_hour_and_sends_only_once_the_owner_has_switched_it_on():
    text = WORKFLOW.read_text()
    assert "workflow_dispatch:" in text
    (cron,) = re.findall(r'^\s+- cron: "([^"]+)"$', text, re.M)
    minute, hour = cron.split()[:2]
    assert hour == "*" and minute != "0"
    assert "RADAR_ADMIN_NOTICE_LIVE: ${{ vars.RADAR_ADMIN_NOTICE_LIVE }}" in text
    assert 'if [ "$RADAR_ADMIN_NOTICE_LIVE" = "true" ]' in text
    assert "python -m pipeline.admin_notice --send" in text
    assert "python -m pipeline.admin_notice\n" in text  # the dry run
    assert "RESEND_API_KEY: ${{ secrets.RESEND_API_KEY }}" in text
