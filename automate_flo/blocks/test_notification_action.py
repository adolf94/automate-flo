import pathlib

from automate_flo import (
    DoubleExpr,
    FlowBeginning,
    IntegerExpr,
    NotificationAction,
    NotificationShow,
    VariableExpr,
    parse_flow,
    write_flow,
)

FIXTURE = pathlib.Path(__file__).parent / "notification_action_sample.flo"


def test_notification_action_real_export_parses_fully():
    """The fixture is a genuine Automate v115 export built on-device
    (Flow begin -> Show notification -> Notification action with three
    buttons, a 3h timeout and an output variable). It must parse with
    no unknown type ids and no trailing bytes -- this exercises the
    whole 1276 field layout plus the IntegerExpr(0) proceed encoding
    end-to-end.

    No byte-exact rewrite test is possible for this fixture: the app
    exported it at file version 115 while this library writes 114."""
    flow = parse_flow(FIXTURE.read_bytes())

    assert flow["version"] == 115
    begin = flow["blocks"][0]
    assert isinstance(begin, FlowBeginning)

    ns = begin.on_complete
    assert isinstance(ns, NotificationShow)
    assert ns.title.value == "Show"
    assert ns.message.value == "Tes"
    # Proceed: "Immediately", as the Notification action docs require.
    assert isinstance(ns.continuity, IntegerExpr)
    assert ns.continuity.value == 0

    na = ns.on_positive
    assert isinstance(na, NotificationAction)
    assert na.primary_label.value == "Action1"
    assert na.secondary_label.value == "Action2"
    assert na.tertiary_label.value == "Action 3"
    assert na.primary_icon_uri.value.endswith("/icons/61442")
    assert na.secondary_icon_uri.value.endswith("/icons/61446")
    assert na.tertiary_icon_uri.value.endswith("/icons/61443")
    assert isinstance(na.timeout, DoubleExpr)
    assert na.timeout.value == 10800.0
    assert isinstance(na.var_action_index, VariableExpr)
    assert na.var_action_index.name == "output_id"


def test_notification_action_roundtrip():
    begin = FlowBeginning(stmt_id=1, cell_x=0, cell_y=0, title="")
    ns = NotificationShow(
        stmt_id=2, cell_x=0, cell_y=6, title="T", message="M",
        continuity=IntegerExpr(0),
    )
    na = NotificationAction(
        stmt_id=3, cell_x=0, cell_y=12,
        primary_label="Keep Connected",
        timeout=DoubleExpr(1800.0),
        var_action_index=VariableExpr("action_index"),
    )
    begin.on_complete = ns
    ns.on_positive = na

    data = write_flow([begin, ns, na], next_id=4)  # ALL blocks, see write_flow
    flow = parse_flow(data)

    na2 = flow["blocks"][0].on_complete.on_positive
    assert isinstance(na2, NotificationAction)
    assert na2.primary_label.value == "Keep Connected"
    assert na2.secondary_label is None
    assert na2.timeout.value == 1800.0
    assert na2.var_action_index.name == "action_index"
