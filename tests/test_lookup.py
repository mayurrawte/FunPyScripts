import indian_railway_stations as irs


def test_get_exact_code():
    st = irs.get("NDLS")
    assert st is not None
    assert st.code == "NDLS"
    assert "delhi" in st.name.lower()


def test_get_is_case_insensitive_and_strips():
    assert irs.get("ndls") == irs.get(" NDLS ") == irs.get("NDLS")


def test_get_unknown_returns_none():
    assert irs.get("ZZZZ_NOPE") is None
    assert irs.get("") is None


def test_dataset_is_substantial():
    stations = irs.all_stations()
    assert len(stations) > 8000
    assert all(s.code and s.name for s in stations)


def test_search_substring():
    results = irs.search("delhi")
    assert results
    assert any("delhi" in s.name.lower() for s in results)
    assert len(results) <= 10


def test_search_respects_limit():
    assert len(irs.search("nagar", limit=3)) <= 3


def test_search_fuzzy_handles_typos():
    results = irs.search("mumbia")  # typo for "mumbai"
    assert any("mumbai" in s.name.lower() for s in results)


def test_search_empty_query():
    assert irs.search("") == []
    assert irs.search("   ") == []


def test_by_zone_and_by_state():
    nwr = irs.by_zone("nwr")
    assert nwr and all(s.zone and s.zone.upper() == "NWR" for s in nwr)
    raj = irs.by_state("Rajasthan")
    assert raj and all(s.state == "Rajasthan" for s in raj)


def test_has_location_flag():
    located = [s for s in irs.all_stations() if s.has_location]
    assert len(located) > 5000
    for s in located:
        assert -90 <= s.lat <= 90 and -180 <= s.lng <= 180
