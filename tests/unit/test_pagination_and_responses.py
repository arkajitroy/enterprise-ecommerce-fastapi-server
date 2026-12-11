"""Unit tests for pagination primitives and response envelopes."""

from __future__ import annotations

from uuid import uuid4

import pytest
from pydantic import ValidationError

from ecommerce.core.exceptions import ValidationFailedError
from ecommerce.core.pagination import PageParams, decode_cursor, encode_cursor
from ecommerce.core.responses import ok, ok_list


@pytest.mark.unit
def test_page_params_offset_and_bounds() -> None:
    params = PageParams(page=3, page_size=25)
    assert params.offset == 50
    assert params.limit == 25

    with pytest.raises(ValidationError):
        PageParams(page=1, page_size=101)


@pytest.mark.unit
def test_cursor_round_trip_and_invalid() -> None:
    item_id = uuid4()
    token = encode_cursor("2026-12-11T00:00:00Z", item_id)
    sort_key, decoded_id = decode_cursor(token)
    assert sort_key == "2026-12-11T00:00:00Z"
    assert decoded_id == str(item_id)

    with pytest.raises(ValidationFailedError):
        decode_cursor("not-valid-base64!!!")


@pytest.mark.unit
def test_response_envelopes() -> None:
    single = ok({"id": 1}, request_id="req-123")
    assert single.data == {"id": 1}
    assert single.meta.request_id == "req-123"
    assert single.error is None

    listed = ok_list([1, 2], request_id="req-456", page=1, page_size=20, total=2, has_next=False)
    assert listed.data == [1, 2]
    assert listed.meta.total == 2
    assert listed.meta.has_next is False
