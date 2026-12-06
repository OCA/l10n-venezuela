Campos fiscales venezolanos mínimos y sus vistas:

- **Facturas** (`account.move`): fecha y hora del documento, número de
  control, serial de máquina fiscal, número de factura fiscal, número de
  reporte Z, contacto *por cuenta de terceros* y su indicador calculado. Se
  muestran en el formulario y en la lista de facturas.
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
- **Plan de cuentas VEN-NIF** (`ve_ven_nif`): cuentas, grupos, posiciones
  fiscales de Puerto Libre y Exportación, e IVA 0 %, 8 %, 16 % y 31 %.
  Incluye el grupo **Exento** separado del grupo **IVA 0 %**.
  Es un plan adaptado a **VEN-NIF PYME**; no es un catálogo oficial de la
  FCCPV. Incluye ajuste por inflación, impuesto diferido, deterioro de
  inventarios y provisiones.

Las vistas solo filtran por país y tipo de documento. La naturaleza se deriva
del RIF y el tipo de persona combina la naturaleza con la residencia fiscal
seleccionada; las validaciones fiscales, las reglas de visibilidad por medio
de emisión y los reportes están en `l10n_ve_seniat`, que depende de este
módulo.
