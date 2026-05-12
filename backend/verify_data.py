"""
Script para verificar y mostrar un resumen de todos los datos en la base de datos
Útil para confirmar que los datos se insertaron correctamente
"""
import os
import django
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.authentication.models import Usuario
from apps.clientes.models import Cliente, ClienteFechaImportante
from apps.inventario.models import Producto, Categoria
from apps.ventas.models import Venta, DetalleVenta, Pago
from apps.pedidos.models import Pedido
from apps.cupones.models import Cupon
from apps.mermas.models import Merma
from apps.proveedores.models import Proveedor, Compra, DetalleCompra
from apps.contabilidad.models import MovimientoFinanciero


def verify_data():
    print("\n" + "="*80)
    print("VERIFICACIÓN DE DATOS EN LA BASE DE DATOS")
    print("="*80)

    # ============================================================
    # USUARIOS
    # ============================================================
    print("\n[USUARIOS]")
    print("-" * 80)
    usuarios = Usuario.objects.all()
    print(f"Total: {usuarios.count()}")
    for usuario in usuarios:
        print(f"  - {usuario.nombre} ({usuario.email}) - Rol: {usuario.rol}")

    # ============================================================
    # CLIENTES
    # ============================================================
    print("\n[CLIENTES]")
    print("-" * 80)
    clientes = Cliente.objects.all()
    print(f"Total: {clientes.count()}")
    print(f"\nPrimeros 10 clientes:")
    for cliente in clientes[:10]:
        print(f"  ID: {cliente.id}")
        print(f"    Nombre: {cliente.nombre}")
        print(f"    Teléfono: {cliente.telefono}")
        print(f"    Email: {cliente.email or 'N/A'}")
        print(f"    Total compras: {cliente.total_compras}")
        print(f"    Total gastado: S/ {cliente.total_gastado}")
        print(f"    Es VIP: {cliente.es_vip}")
        print()

    # Fechas importantes
    fechas_importantes = ClienteFechaImportante.objects.all()
    print(f"Fechas importantes: {fechas_importantes.count()}")
    for fecha in fechas_importantes[:5]:
        print(f"  - {fecha.cliente.nombre}: {fecha.get_tipo_fecha_display()} ({fecha.fecha})")

    # ============================================================
    # CATEGORÍAS Y PRODUCTOS
    # ============================================================
    print("\n[CATEGORÍAS Y PRODUCTOS]")
    print("-" * 80)
    categorias = Categoria.objects.all()
    print(f"Total categorías: {categorias.count()}")
    for categoria in categorias[:5]:
        print(f"  - {categoria.nombre}")

    productos = Producto.objects.all()
    print(f"\nTotal productos: {productos.count()}")
    print(f"Primeros 10 productos:")
    for producto in productos[:10]:
        print(f"  ID: {producto.id} - {producto.nombre} (Categoría: {producto.categoria.nombre})")

    # ============================================================
    # PEDIDOS
    # ============================================================
    print("\n[PEDIDOS]")
    print("-" * 80)
    pedidos = Pedido.objects.all()
    print(f"Total: {pedidos.count()}")

    estados_pedidos = {}
    for pedido in pedidos:
        estado = pedido.estado
        estados_pedidos[estado] = estados_pedidos.get(estado, 0) + 1

    print(f"\nDistribución por estado:")
    for estado, count in sorted(estados_pedidos.items()):
        print(f"  - {estado}: {count}")

    print(f"\nPrimeros 5 pedidos:")
    for pedido in pedidos[:5]:
        print(f"  ID: {pedido.id}")
        print(f"    Cliente: {pedido.cliente.nombre}")
        print(f"    Estado: {pedido.estado}")
        print(f"    Fecha entrega: {pedido.fecha_entrega}")
        print(f"    Total: S/ {pedido.total}")
        print()

    # ============================================================
    # VENTAS
    # ============================================================
    print("\n[VENTAS]")
    print("-" * 80)
    ventas = Venta.objects.all()
    print(f"Total: {ventas.count()}")

    estados_ventas = {}
    for venta in ventas:
        estado = venta.estado
        estados_ventas[estado] = estados_ventas.get(estado, 0) + 1

    print(f"\nDistribución por estado:")
    for estado, count in sorted(estados_ventas.items()):
        print(f"  - {estado}: {count}")

    total_ventas = sum(venta.total for venta in ventas)
    print(f"\nTotal en ventas: S/ {total_ventas}")

    print(f"\nPrimeros 5 ventas:")
    for venta in ventas[:5]:
        print(f"  ID: {venta.id}")
        print(f"    Cliente: {venta.cliente.nombre}")
        print(f"    Vendedor: {venta.vendedor.nombre}")
        print(f"    Estado: {venta.estado}")
        print(f"    Subtotal: S/ {venta.subtotal}")
        print(f"    Descuento: S/ {venta.descuento}")
        print(f"    Total: S/ {venta.total}")

        # Detalles de venta
        detalles = DetalleVenta.objects.filter(venta=venta)
        print(f"    Productos ({detalles.count()}):")
        for detalle in detalles:
            print(f"      - {detalle.producto.nombre} x{detalle.cantidad} @ S/ {detalle.precio_unitario}")
        print()

    # Pagos
    pagos = Pago.objects.all()
    print(f"Total pagos: {pagos.count()}")
    metodos_pago = {}
    for pago in pagos:
        metodo = pago.metodo
        metodos_pago[metodo] = metodos_pago.get(metodo, 0) + 1

    print(f"Métodos de pago:")
    for metodo, count in sorted(metodos_pago.items()):
        print(f"  - {metodo}: {count}")

    # ============================================================
    # CUPONES
    # ============================================================
    print("\n[CUPONES]")
    print("-" * 80)
    cupones = Cupon.objects.all()
    print(f"Total: {cupones.count()}")

    cupones_usados = cupones.filter(usado=True).count()
    cupones_disponibles = cupones.filter(usado=False).count()
    print(f"  - Usados: {cupones_usados}")
    print(f"  - Disponibles: {cupones_disponibles}")

    total_descuentos = sum(cupon.descuento for cupon in cupones)
    print(f"\nTotal en descuentos: S/ {total_descuentos}")

    print(f"\nPrimeros 5 cupones:")
    for cupon in cupones[:5]:
        status = "USADO" if cupon.usado else "DISPONIBLE"
        print(f"  {status}: {cupon.codigo}")
        print(f"    Cliente: {cupon.cliente.nombre}")
        print(f"    Descuento: S/ {cupon.descuento}")
        print(f"    Expira: {cupon.fecha_expiracion}")
        if cupon.usado:
            print(f"    Usado: {cupon.fecha_uso}")
        print()

    # ============================================================
    # MERMAS
    # ============================================================
    print("\n[MERMAS]")
    print("-" * 80)
    mermas = Merma.objects.all()
    print(f"Total: {mermas.count()}")

    motivos_merma = {}
    for merma in mermas:
        motivo = merma.motivo
        motivos_merma[motivo] = motivos_merma.get(motivo, 0) + 1

    print(f"\nDistribución por motivo:")
    for motivo, count in sorted(motivos_merma.items()):
        print(f"  - {motivo}: {count}")

    total_costo_mermas = sum(merma.costo_estimado for merma in mermas)
    print(f"\nCosto total de mermas: S/ {total_costo_mermas}")

    print(f"\nPrimeros 5 mermas:")
    for merma in mermas[:5]:
        print(f"  ID: {merma.id}")
        print(f"    Producto: {merma.producto.nombre}")
        print(f"    Cantidad: {merma.cantidad}")
        print(f"    Motivo: {merma.motivo}")
        print(f"    Costo estimado: S/ {merma.costo_estimado}")
        print()

    # ============================================================
    # PROVEEDORES Y COMPRAS
    # ============================================================
    print("\n[PROVEEDORES Y COMPRAS]")
    print("-" * 80)
    proveedores = Proveedor.objects.all()
    print(f"Total proveedores: {proveedores.count()}")
    for proveedor in proveedores[:5]:
        print(f"  - {proveedor.nombre}")

    compras = Compra.objects.all()
    print(f"\nTotal compras: {compras.count()}")

    total_compras = sum(compra.total for compra in compras)
    print(f"Total en compras: S/ {total_compras}")

    print(f"\nPrimeros 5 compras:")
    for compra in compras[:5]:
        print(f"  ID: {compra.id}")
        print(f"    Proveedor: {compra.proveedor.nombre}")
        print(f"    Fecha: {compra.fecha}")
        print(f"    Total: S/ {compra.total}")

        # Detalles de compra
        detalles = DetalleCompra.objects.filter(compra=compra)
        print(f"    Productos ({detalles.count()}):")
        for detalle in detalles:
            print(f"      - {detalle.producto.nombre} x{detalle.cantidad} @ S/ {detalle.costo}")
        print()

    # ============================================================
    # MOVIMIENTOS FINANCIEROS
    # ============================================================
    print("\n[MOVIMIENTOS FINANCIEROS]")
    print("-" * 80)
    movimientos = MovimientoFinanciero.objects.all()
    print(f"Total: {movimientos.count()}")

    ingresos = movimientos.filter(tipo='ingreso')
    egresos = movimientos.filter(tipo='egreso')

    total_ingresos = sum(mov.monto for mov in ingresos)
    total_egresos = sum(mov.monto for mov in egresos)
    balance = total_ingresos - total_egresos

    print(f"\nResumen financiero:")
    print(f"  - Total ingresos: S/ {total_ingresos}")
    print(f"  - Total egresos: S/ {total_egresos}")
    print(f"  - Balance: S/ {balance}")

    print(f"\nDistribución de categorías:")
    categorias_mov = {}
    for mov in movimientos:
        cat = mov.categoria
        categorias_mov[cat] = categorias_mov.get(cat, 0) + 1

    for categoria, count in sorted(categorias_mov.items()):
        print(f"  - {categoria}: {count}")

    print(f"\nPrimeros 10 movimientos:")
    for mov in movimientos[:10]:
        tipo_icon = "+" if mov.tipo == 'ingreso' else "-"
        print(f"  {tipo_icon} {mov.categoria}: S/ {mov.monto} ({mov.descripcion})")

    # ============================================================
    # RESUMEN GENERAL
    # ============================================================
    print("\n" + "="*80)
    print("RESUMEN GENERAL")
    print("="*80)
    print(f"\nUsuarios: {usuarios.count()}")
    print(f"Clientes: {clientes.count()}")
    print(f"Productos: {productos.count()}")
    print(f"Pedidos: {pedidos.count()}")
    print(f"Ventas: {ventas.count()}")
    print(f"Cupones: {cupones.count()}")
    print(f"Mermas: {mermas.count()}")
    print(f"Compras: {compras.count()}")
    print(f"Movimientos Financieros: {movimientos.count()}")

    total_registros = (usuarios.count() + clientes.count() + productos.count() +
                       pedidos.count() + ventas.count() + cupones.count() +
                       mermas.count() + compras.count() + movimientos.count())

    print(f"\nTotal registros: {total_registros}")

    print(f"\nFinanzas:")
    print(f"  - Ingresos totales: S/ {total_ingresos}")
    print(f"  - Egresos totales: S/ {total_egresos}")
    print(f"  - Balance: S/ {balance}")
    print(f"  - Ventas totales: S/ {total_ventas}")
    print(f"  - Compras totales: S/ {total_compras}")
    print(f"  - Mermas totales: S/ {total_costo_mermas}")

    print("\n" + "="*80 + "\n")


if __name__ == '__main__':
    verify_data()
