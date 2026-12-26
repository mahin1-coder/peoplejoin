import pytest

from async_collab.core.person import Person
from data_preparation.spider.spider_common import (
    AsyncCollabSpider,
    AsyncCollabTenantData,
)


def make_example(query, tables, owners):
    datum = AsyncCollabSpider(
        datum_id="example",
        question="Example question",
        db_id="example",
        table_names=tables,
        gold_sql_query=query,
        execution_result="[]",
        tenant_id="example",
        reference_people=["primary", "stored"],
    )
    tenant = AsyncCollabTenantData(
        tenant_id="example",
        primary_user=Person("primary", "Primary", "primary@example.com"),
        users=[],
        user_id_to_documents={},
        user_id_to_descriptions={},
        user_id_to_table_names=owners,
    )
    return datum, tenant


@pytest.mark.parametrize(
    ("identifier", "table"),
    [("PersonFriend", "person friend"), ("GRADECONVERSION", "grade conversion")],
)
def test_reference_people_include_all_holders_of_compact_sql_name(identifier, table):
    datum, tenant = make_example(
        f"SELECT * FROM base JOIN {identifier} ON base.id = {identifier}.id",
        ["base", table, "other"],
        {
            "primary": ["base"],
            "first": [table],
            "second": [table],
            "unrelated": ["other"],
        },
    )

    assert datum.get_reference_people_excluding_primary(tenant) == {
        "stored",
        "first",
        "second",
    }
    assert datum.get_reference_people() == {"primary", "stored"}


@pytest.mark.parametrize(
    "schema", [["personfriend", "person friend"], ["person friend", "person fri end"]]
)
def test_compact_lookup_respects_exact_or_ambiguous_schema_names(schema):
    # A table can be present in the schema even if no user holds it.
    datum, tenant = make_example(
        "SELECT * FROM PersonFriend", schema, {"other": ["person friend"]}
    )

    assert datum.get_reference_people_excluding_primary(tenant) == {"stored"}
