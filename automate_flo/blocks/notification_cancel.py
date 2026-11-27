from ..base import Action

TYPE_ID = 1102


class NotificationCancel(Action):
    """id 1102, UI name "Notification cancel". An action block that
    cancels a status-bar notification; the fiber proceeds immediately
    without pause. Note (per the official docs): notifications for
    "ongoing events" can't be cancelled.

    Extends Action (plain -- NO continuity field). One input argument,
    the notification id, written as a single expression object AFTER
    onComplete:

      header:     stmtId, cellX, cellY, onComplete   (Action)
      argument:   varNotificationId                  (expression; null =
                  cancel any notification shown by this fiber -- the
                  block's default)

    Reverse-engineering provenance: decoded from a real-device Automate
    v115 export (the "[2.2]Phone Integration with financeApp" flow,
    byte offset 359), where the block's id argument is a
    VariableExpr("error_notif_id") -- the variable the paired
    NotificationShow block assigns its key to, confirming the field
    semantics. The surrounding chain (Delay seconds DoubleExpr(300.0)
    and the parent notification's title StringExpr) pins the alignment
    byte-exactly."""
    type_id = TYPE_ID

    def __init__(self, stmt_id, cell_x=0, cell_y=0, on_complete=None,
                 var_notification_id=None):
        super().__init__(stmt_id, cell_x, cell_y, on_complete)
        self.var_notification_id = var_notification_id

    def write_fields(self, writer):
        super().write_fields(writer)
        writer.write_object(self.var_notification_id)

    def read_fields(self, reader):
        super().read_fields(reader)
        self.var_notification_id = reader.read_object()

    def describe(self):
        return (f"NotificationCancel(id={self.stmt_id}, "
                f"varNotificationId={self.var_notification_id!r})")
