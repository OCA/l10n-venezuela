Campos fiscales venezolanos mínimos y sus vistas:

- **Facturas** (`account.move`): fecha y hora del documento, número de
  control, serial de máquina fiscal, número de factura fiscal, número de
  reporte Z y contacto *por cuenta de terceros*. Se muestran en el formulario
  y en la lista de facturas.
- **Grupos de impuestos** (`account.tax.group`): tipo de alícuota SENIAT
  (exento, general, reducida y adicional), en el formulario y en la lista.
- **Diarios** (`account.journal`): medio de emisión (contingencia, máquina
  fiscal o facturación digital) y facturación por cuenta de terceros, visible
  solo con facturación digital, en el segundo grupo del formulario del diario.
- **Contactos y compañías**: tipo de contribuyente y clasificación fiscal
  de la persona (naturaleza, residencia fiscal y tipo de persona), en sus
  formularios y en la lista de contactos.
- **País Venezuela**: etiqueta **RIF/CI**, moneda **VES** y código postal
  opcional.

El plan de cuentas VEN-NIF está en el módulo `l10n_ve_vennif_chart`.

Las vistas solo filtran por país y tipo de documento. La naturaleza se deriva
del RIF y el tipo de persona combina la naturaleza con la residencia fiscal
seleccionada. Este módulo no incluye reportes. Su única validación fiscal es
la unicidad del número de control por emisor en compañías venezolanas: la
compañía para documentos de venta y el proveedor para documentos de compra,
entre facturas, notas de crédito y notas de débito.
