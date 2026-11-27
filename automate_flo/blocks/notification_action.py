from ..base import Decision

TYPE_ID = 1276


class NotificationAction(Decision):
    """id 1276, UI name "Notification action". A decision block that
    presents action buttons on the status-bar notification the fiber is
    already showing, and pauses until the user clicks one, cancels/
    hides the notification, or the timeout expires. Per the official
    block docs, pair it with a NotificationShow block whose Proceed
    option is set to "Immediately" (i.e. continuity=IntegerExpr(0))
    placed immediately before this one on the same fiber.

    Extends Decision DIRECTLY (like ExpressionDecision) -- onPositive/
    onNegative but NO continuity field, no onComplete.

    Reverse-engineering provenance (type id absent from the Q3/g.java
    notes; layout confirmed byte-exact against TWO real-device
    Automate v115 exports, each containing two instances of this
    block with structurally identical byte patterns):

      header:     stmtId, cellX, cellY                (Block)
      outputs:    onPositive, onNegative              (Decision)
      arguments:  primary label, primary icon URI,
                  secondary label, secondary icon URI,
                  tertiary label, tertiary icon URI,   (StringExpr,
                  timeout,                            DoubleExpr)
      output var: varActionIndex                      (VariableExpr;
                  assigned 0/1/2 per the clicked button)

    Argument order matches the official documentation's Input/output
    argument lists exactly. On a button click the fiber proceeds
    through the YES path with all buttons removed (notification left
    visible); the NO path is taken when the notification was cancelled
    or hidden, or the timeout expired. Button icons are optional on
    Android 6+ (observed real flows use
    content://com.llamalab.automate.provider/icons/<id> URIs)."""
    type_id = TYPE_ID

    def __init__(self, stmt_id, cell_x=0, cell_y=0, on_positive=None,
                 on_negative=None, primary_label=None, primary_icon_uri=None,
                 secondary_label=None, secondary_icon_uri=None,
                 tertiary_label=None, tertiary_icon_uri=None, timeout=None,
                 var_action_index=None):
        super().__init__(stmt_id, cell_x, cell_y, on_complete=None)
        self.on_positive = on_positive
        self.on_negative = on_negative
        self.primary_label = primary_label
        self.primary_icon_uri = primary_icon_uri
        self.secondary_label = secondary_label
        self.secondary_icon_uri = secondary_icon_uri
        self.tertiary_label = tertiary_label
        self.tertiary_icon_uri = tertiary_icon_uri
        self.timeout = timeout
        self.var_action_index = var_action_index

    def write_fields(self, writer):
        super().write_fields(writer)
        writer.write_object(writer.wrap_str(self.primary_label))
        writer.write_object(writer.wrap_str(self.primary_icon_uri))
        writer.write_object(writer.wrap_str(self.secondary_label))
        writer.write_object(writer.wrap_str(self.secondary_icon_uri))
        writer.write_object(writer.wrap_str(self.tertiary_label))
        writer.write_object(writer.wrap_str(self.tertiary_icon_uri))
        writer.write_object(self.timeout)
        writer.write_object(self.var_action_index)

    def read_fields(self, reader):
        super().read_fields(reader)
        self.primary_label = reader.read_object()
        self.primary_icon_uri = reader.read_object()
        self.secondary_label = reader.read_object()
        self.secondary_icon_uri = reader.read_object()
        self.tertiary_label = reader.read_object()
        self.tertiary_icon_uri = reader.read_object()
        self.timeout = reader.read_object()
        self.var_action_index = reader.read_object()

    def describe(self):
        return (f"NotificationAction(id={self.stmt_id}, "
                f"label={getattr(self.primary_label, 'value', None)!r})")
