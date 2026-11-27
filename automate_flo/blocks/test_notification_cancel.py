import pathlib

from automate_flo import (
    DoubleExpr,
    FlowBeginning,
    NotificationCancel,
    NotificationShow,
    VariableExpr,
    parse_flow,
    write_flow,
)

FIXTURE = pathlib.Path(__file__).parent / "notification_action_sample.flo"


def test_notification_cancel_roundtrip():
    """Layout per the reverse-engineered field order (see the block's
    docstring): Action header + ONE expression field, the notification
    id, AFTER onComplete -- null means "any notification shown by this
    fiber"."""
    begin = FlowBeginning(stmt_id=1, cell_x=0, cell_y=0, title="")
    ns = NotificationShow(stmt_id=2, cell_x=0, cell_y=6, title="T",
                          message="M", var_key=VariableExpr("notif_id"))
    nc = NotificationCancel(stmt_id=3, cell_x=0, cell_y=12,
                            on_complete=None,
                            var_notification_id=VariableExpr("notif_id"))
    begin.on_complete = ns
    ns.on_positive = nc

    data = write_flow([begin, ns, nc], next_id=4)  # ALL blocks
    flow = parse_flow(data)

    nc2 = flow["blocks"][0].on_complete.on_positive
    assert isinstance(nc2, NotificationCancel)
    assert isinstance(nc2.var_notification_id, VariableExpr)
    assert nc2.var_notification_id.name == "notif_id"
    assert nc2.on_complete is None


def test_notification_cancel_default_id_is_null():
    begin = FlowBeginning(stmt_id=1, cell_x=0, cell_y=0, title="")
    ns = NotificationShow(stmt_id=2, cell_x=0, cell_y=6, title="T",
                          message="M")
    nc = NotificationCancel(stmt_id=3, cell_x=0, cell_y=12)  # default id
    begin.on_complete = ns
    ns.on_positive = nc

    data = write_flow([begin, ns, nc], next_id=4)
    flow = parse_flow(data)

    nc2 = flow["blocks"][0].on_complete.on_positive
    assert isinstance(nc2, NotificationCancel)
    assert nc2.var_notification_id is None
