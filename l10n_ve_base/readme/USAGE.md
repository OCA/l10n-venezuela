En una compañía venezolana:

1. En **Contabilidad > Clientes > Facturas**, la factura muestra el número de
   control, los datos de máquina fiscal (serial, N° de factura y reporte Z),
   la fecha del documento y el contacto *por cuenta de terceros*. La lista
   agrega el número de control y, como columnas opcionales, los datos de
   máquina fiscal y la fecha del documento.
2. En **Contabilidad > Configuración > Grupos de impuestos**, cada grupo tiene
   su tipo de alícuota SENIAT.
3. En **Contabilidad > Configuración > Diarios**, el segundo grupo del
   formulario del diario de ventas indica el medio de emisión. Con el medio
   **Facturación digital** aparece la opción **Facturación por cuenta de
   terceros**; al activarla, las facturas de cliente de ese diario muestran el
   contacto *por cuenta de terceros*.
4. En el formulario del contacto y de la compañía se indica el tipo de
   contribuyente. En el contacto también se selecciona la residencia fiscal y
   se calculan la naturaleza (natural/jurídica) y el tipo de persona
   (PN/PJ residente o no residente/domiciliada). La compañía muestra esa misma
   clasificación, con la residencia editable. El tipo de persona se puede
   agregar como columna opcional en la lista de contactos.

Los datos de máquina fiscal solo aparecen si el diario de la factura usa el
medio **Máquina fiscal** y la factura no es por cuenta de terceros; se llenan
después de confirmar. La fecha y hora del documento se sincroniza con la
fecha de la factura; si queda vacía, al confirmar se completa con la fecha de
la factura y la hora actual. El número de control se edita en borrador cuando
el diario usa contingencia o máquina fiscal, y es obligatorio con los medios
que no lo asignan automáticamente. La fecha del documento y el contacto por
cuenta de terceros dejan de ser editables al confirmar la factura. En facturas
de proveedor el contacto por cuenta de terceros se muestra siempre en
borrador; al confirmar, solo queda visible si tiene un tercero asignado. Con
`l10n_ve_seniat` instalado, el número de control además se muestra según el
talonario del diario.
