import json
from threading import Thread
from urllib.request import urlopen

from jobfeed.api import DATA_PATH, make_server
from jobfeed.feed import load, search


def test_search_sorts_then_dedupes_without_mutating_records():
    base = dict(company="Acme", city="bangalore", title="Data Analyst", experience="0-2 yrs")
    older = dict(base, id="old", posted_on="2026-11-01")
    newest = dict(base, id="new", city="BENGALURU", title="DATA ANALYST", posted_on="2026-11-20")
    other = dict(base, id="other", company="Orbit", posted_on="2026-11-12")
    senior = dict(base, id="senior", company="Optic", experience="5+ years", posted_on="2026-11-30")
    jobs = [older, other, senior, newest]
    assert [j["id"] for j in search(jobs, city=" Bangalore ", role_contains=" analyst ")] == ["new", "other"]
    assert [j["id"] for j in search(jobs, fresher_only=False)] == ["senior", "new", "other"]
    assert search(jobs, city="Pune") == []
    assert newest["city"] == "BENGALURU"


def test_jobs_endpoint_matches_feed_and_returns_json():
    with make_server(port=0) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            port = server.server_address[1]
            with urlopen(f"http://127.0.0.1:{port}/jobs?city=Pune&q=analyst", timeout=3) as response:
                assert response.status == 200
                assert response.headers.get_content_type() == "application/json"
                result = json.load(response)
            assert result
            assert result == search(load(DATA_PATH), city="Pune", role_contains="analyst")
        finally:
            server.shutdown()
            thread.join(timeout=3)
