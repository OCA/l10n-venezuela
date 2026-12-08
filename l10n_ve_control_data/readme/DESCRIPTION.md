Control number of Venezuelan customer documents issued through a digital
printing house or a fiscal machine (journal emission medium **Digital
invoicing** or **Fiscal machine**).

Odoo never generates the control number: the authorized digital printing
house or the fiscal machine assigns it after the document is posted, and a
connector module writes it back. This module:

- offers connectors a single entry point to write the control number once on
  a posted document, optionally with the synchronization date and time;
- forbids typing or changing that control number by hand, in any state and
  whatever the context of the call;
- marks the document as *Control Number Received*, which keeps the number,
  the document date and the journal locked even after a reset to draft or a
  later change of the journal emission medium.

The emission medium of a journal cannot be switched to or from **Digital
invoicing** or **Fiscal machine** while the journal has documents with a
typed control number.

Journals with the **Contingency** medium, vendor bills and companies outside
Venezuela are not affected.
