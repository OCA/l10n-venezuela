On customer documents of a *Digital invoicing* or *Fiscal machine* journal
the control number is read-only and never required in the form; the form
shows whether it was received. Connector modules call, on a posted document:

``` python
move._l10n_ve_assign_control_data("00-00000001", document_datetime)
```

`document_datetime` is optional (naive UTC datetime, as stored by Odoo) and
fills the document date of `l10n_ve_base`. Calling again with the same number
is a no-op, so connectors can retry; a different number is rejected.

The method is private, so it cannot be called through RPC.
