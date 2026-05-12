"""
Script para generar datos históricos masivos para visualización de estadísticas
Genera 100+ registros por tabla con datos realistas distribuidos en los últimos 6 meses
Todos los datos coinciden con las relaciones FK/PK
"""
import os
import django
import random
from datetime import datetime, timedelta, date
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.authentication.models import Usuario, Rol
from apps.clientes.models import Cliente, ClienteFechaImportante
from apps.inventario.models import Producto, Categoria
from apps.ventas.models import Venta, DetalleVenta, Pago
from apps.pedidos.models import Pedido
from apps.cupones.models import Cupon
from apps.mermas.models import Merma
from apps.proveedores.models import Proveedor, Compra, DetalleCompra
from apps.contabilidad.models import MovimientoFinanciero
from django.utils import timezone


# Datos base para generar registros realistas
NOMBRES = [
    'Juan', 'Maria', 'Carlos', 'Ana', 'Pedro', 'Rosa', 'Miguel', 'Laura',
    'Diego', 'Sofia', 'Luis', 'Carmen', 'Jorge', 'Isabel', 'Ricardo',
    'Valentina', 'Fernando', 'Gabriela', 'Antonio', 'Martina', 'Roberto',
    'Alejandra', 'Francisco', 'Daniela', 'Javier', 'Catalina', 'Andres',
    'Francisca', 'Manuel', 'Beatriz', 'Raul', 'Veronica', 'Sergio', 'Lorena'
]

APELLIDOS = [
    'Garcia', 'Rodriguez', 'Martinez', 'Lopez', 'Gonzalez', 'Hernandez',
    'Perez', 'Sanchez', 'Ramirez', 'Torres', 'Flores', 'Rivera',
    'Cruz', 'Morales', 'Gutierrez', 'Vargas', 'Castillo', 'Romero',
    'Medina', 'Soto', 'Fuentes', 'Reyes', 'Diaz', 'Vega', 'Ruiz'
]

PRODUCTOS_NOMBRES = [
    'Rosa Roja', 'Rosa Blanca', 'Rosa Rosada', 'Girasol', 'Lirio Blanco',
    'Orquídea Morada', 'Orquídea Blanca', 'Clavel Rojo', 'Clavel Rosado',
    'Tulipán Rojo', 'Tulipán Amarillo', 'Margarita', 'Dalia', 'Loto',
    'Flor de Cerezo', 'Magnolia', 'Azalea', 'Hortensia', 'Peonía',
    'Ramo Mixto Pequeño', 'Ramo Mixto Mediano', 'Ramo Mixto Grande',
    'Arreglo Floral Premium', 'Caja Sorpresa', 'Bouquet Elegante'
]

DESCRIPCIONES_PEDIDOS = [
    'Ramo de rosas para evento especial',
    'Arreglo floral para cumpleaños',
    'Bouquet de girasoles',
    'Caja sorpresa con chocolates',
    'Arreglo orquídea premium',
    'Ramo clásico 12 rosas',
    'Flores para boda',
    'Arreglo para aniversario',
    'Flores de condolencias',
    'Ramo para graduación'
]

MOTIVOS_MERMA = ['marchito', 'roto', 'sobrante', 'vencido', 'dañado']

DESCRIPCIONES_MERMA = [
    'Flores marchitas por falta de agua',
    'Producto dañado en transporte',
    'Stock sobrante de promoción',
    'Producto vencido',
    'Daño por manipulación',
    'Defecto de calidad',
    'Pérdida en almacén'
]

CATEGORIAS_FINANCIERAS = [
    'venta', 'compra', 'salario', 'alquiler', 'servicios',
    'transporte', 'publicidad', 'mantenimiento', 'otro_ingreso', 'otro_egreso'
]


def seed_massive_data():
    print("\n" + "="*70)
    print("GENERANDO DATOS HISTORICOS MASIVOS")
    print("="*70)

    # Obtener o crear usuarios
    admin, _ = Usuario.objects.get_or_create(
        email='admin@floreria.com',
        defaults={'nombre': 'Admin', 'rol': 'admin'}
    )
    vendedor, _ = Usuario.objects.get_or_create(
        email='vendedor@floreria.com',
        defaults={'nombre': 'Vendedor', 'rol': 'vendedor'}
    )
    cajero, _ = Usuario.objects.get_or_create(
        email='cajero@floreria.com',
        defaults={'nombre': 'Cajero', 'rol': 'cajero'}
    )

    usuarios = [admin, vendedor, cajero]

    # Obtener datos existentes
    clientes = list(Cliente.objects.all())
    productos = list(Producto.objects.all())
    proveedores = list(Proveedor.objects.all())

    if not all([clientes, productos, proveedores]):
        print("ERROR: Ejecuta init_db.py primero para crear datos base")
        return

    # Rango de fechas: últimos 6 meses
    hoy = timezone.now()
    hace_6_meses = hoy - timedelta(days=180)

    # ============================================================
    # 1. CLIENTES ADICIONALES (50 más)
    # ============================================================
    print("\n[1/8] Generando 50 clientes adicionales...")
    clientes_creados = 0

    for i in range(50):
        nombre = f"{random.choice(NOMBRES)} {random.choice(APELLIDOS)}"
        telefono = f"9{random.randint(10000000, 99999999)}"
        email = f"{nombre.lower().replace(' ', '.')}{random.randint(1, 999)}@gmail.com"

        cliente = Cliente.objects.create(
            nombre=nombre,
            telefono=telefono,
            email=email,
            direccion=f"Calle {random.randint(1, 500)}, Lima",
            notas=random.choice([
                'Cliente frecuente',
                'Prefiere rosas',
                'Compra para eventos',
                'Cliente VIP',
                'Nuevo cliente',
                '',
            ])
        )
        clientes_creados += 1

        # Agregar fechas importantes a algunos clientes
        if random.random() < 0.6:
            ClienteFechaImportante.objects.create(
                cliente=cliente,
                tipo_fecha=random.choice(['cumpleanos', 'aniversario', 'otro']),
                fecha=date(2024, random.randint(1, 12), random.randint(1, 28)),
                descripcion=random.choice(['Cumpleaños', 'Aniversario', 'Evento especial', ''])
            )

    clientes = list(Cliente.objects.all())
    print(f"   {clientes_creados} clientes adicionales creados")

    # ============================================================
    # 2. PEDIDOS MASIVOS (100 registros)
    # ============================================================
    print("\n[2/8] Generando 100 pedidos historicos...")
    pedidos_creados = 0
    pedidos_list = []

    for i in range(100):
        cliente = random.choice(clientes)
        fecha_pedido = hace_6_meses + timedelta(days=random.randint(0, 180))
        fecha_entrega = fecha_pedido + timedelta(days=random.randint(1, 14))

        # Estados distribuidos: 60% entregado, 20% pendiente, 15% preparacion, 5% cancelado
        rand = random.random()
        if rand < 0.6:
            estado = 'entregado'
        elif rand < 0.8:
            estado = 'pendiente'
        elif rand < 0.95:
            estado = 'preparacion'
        else:
            estado = 'cancelado'

        pedido = Pedido.objects.create(
            cliente=cliente,
            fecha_entrega=fecha_entrega.date(),
            hora_entrega=f"{random.randint(8, 18):02d}:{random.randint(0, 59):02d}",
            estado=estado,
            descripcion=random.choice(DESCRIPCIONES_PEDIDOS),
            direccion_entrega=cliente.direccion or 'Dirección no especificada',
            adelanto=Decimal(str(random.choice([0, 50, 100, 150, 200]))),
            total=Decimal(str(random.randint(80, 300))),
            usuario_registro=admin,
        )
        pedido.created_at = fecha_pedido
        pedido.save()

        pedidos_list.append(pedido)
        pedidos_creados += 1

    print(f"   {pedidos_creados} pedidos creados")

    # ============================================================
    # 3. VENTAS MASIVAS (150 registros)
    # ============================================================
    print("\n[3/8] Generando 150 ventas historicas...")
    ventas_creados = 0
    ventas_list = []

    for i in range(150):
        fecha = hace_6_meses + timedelta(days=random.randint(0, 180))
        cliente = random.choice(clientes)
        vendedor_asignado = random.choice([vendedor, cajero])

        # 80% completadas, 20% pendientes
        estado = 'completado' if random.random() < 0.8 else 'pendiente'

        # Generar 1-5 productos por venta
        num_productos = random.randint(1, 5)
        subtotal = Decimal('0')

        venta = Venta.objects.create(
            cliente=cliente,
            vendedor=vendedor_asignado,
            estado=estado,
            descuento=Decimal(str(random.choice([0, 5, 10, 15, 20]))),
        )

        for _ in range(num_productos):
            prod = random.choice(productos)
            cantidad = random.randint(1, 5)
            precio = Decimal(str(round(random.uniform(20, 150), 2)))

            DetalleVenta.objects.create(
                venta=venta,
                producto=prod,
                cantidad=cantidad,
                precio_unitario=precio
            )
            subtotal += cantidad * precio

        venta.subtotal = subtotal
        venta.total = subtotal - venta.descuento
        venta.created_at = fecha
        venta.save()

        # Crear pago si está completada
        if estado == 'completado':
            Pago.objects.create(
                venta=venta,
                metodo=random.choice(['efectivo', 'transferencia', 'qr', 'tarjeta']),
                monto=venta.total
            )

        ventas_list.append(venta)
        ventas_creados += 1

    print(f"   {ventas_creados} ventas creadas")

    # ============================================================
    # 4. CUPONES MASIVOS (120 registros)
    # ============================================================
    print("\n[4/8] Generando 120 cupones historicos...")
    cupones_creados = 0

    for i in range(120):
        cliente = random.choice(clientes)
        fecha_creacion = hace_6_meses + timedelta(days=random.randint(0, 180))

        # 60% usados, 40% disponibles
        usado = random.random() < 0.6

        cupon = Cupon.objects.create(
            codigo=Cupon.generar_codigo(),
            cliente=cliente,
            descuento=Decimal(str(random.choice([5, 10, 15, 20, 25, 30]))),
            fecha_expiracion=fecha_creacion.date() + timedelta(days=random.randint(30, 90)),
            usado=usado,
        )
        cupon.created_at = fecha_creacion
        cupon.save()

        if usado:
            cupon.fecha_uso = fecha_creacion + timedelta(days=random.randint(1, 30))
            cupon.save()

        cupones_creados += 1

    print(f"   {cupones_creados} cupones creados")

    # ============================================================
    # 5. MERMAS MASIVAS (80 registros)
    # ============================================================
    print("\n[5/8] Generando 80 mermas historicas...")
    mermas_creadas = 0

    for i in range(80):
        producto = random.choice(productos)
        fecha = hace_6_meses + timedelta(days=random.randint(0, 180))
        cantidad = random.randint(1, 10)

        merma = Merma.objects.create(
            producto=producto,
            cantidad=cantidad,
            motivo=random.choice(MOTIVOS_MERMA),
            descripcion=random.choice(DESCRIPCIONES_MERMA),
            costo_estimado=Decimal(str(round(random.uniform(10, 100), 2))),
            usuario=admin,
            fecha=fecha.date()
        )
        mermas_creadas += 1

    print(f"   {mermas_creadas} mermas creadas")

    # ============================================================
    # 6. COMPRAS MASIVAS (60 registros)
    # ============================================================
    print("\n[6/8] Generando 60 compras historicas...")
    compras_creadas = 0

    for i in range(60):
        proveedor = random.choice(proveedores)
        fecha = hace_6_meses + timedelta(days=random.randint(0, 180))

        # Generar 2-8 productos por compra
        num_productos = random.randint(2, 8)
        total = Decimal('0')

        compra = Compra.objects.create(
            proveedor=proveedor,
            fecha=fecha.date(),
            total=Decimal('0'),
            usuario=admin,
        )
        compra.created_at = fecha
        compra.save()

        for _ in range(num_productos):
            prod = random.choice(productos)
            cantidad = random.randint(5, 50)
            costo = Decimal(str(round(random.uniform(5, 50), 2)))

            DetalleCompra.objects.create(
                compra=compra,
                producto=prod,
                cantidad=cantidad,
                costo=costo
            )
            total += cantidad * costo

        compra.total = total
        compra.save()

        compras_creadas += 1

    print(f"   {compras_creadas} compras creadas")

    # ============================================================
    # 7. MOVIMIENTOS FINANCIEROS MASIVOS (200 registros)
    # ============================================================
    print("\n[7/8] Generando 200 movimientos financieros historicos...")
    movimientos_creados = 0

    for i in range(200):
        fecha = hace_6_meses + timedelta(days=random.randint(0, 180))

        # 60% ingresos, 40% egresos
        if random.random() < 0.6:
            tipo = 'ingreso'
            categoria = random.choice(['venta', 'otro_ingreso'])
            monto = Decimal(str(random.randint(100, 1000)))
        else:
            tipo = 'egreso'
            categoria = random.choice(['compra', 'salario', 'alquiler', 'servicios', 'transporte', 'otro_egreso'])
            monto = Decimal(str(random.randint(50, 500)))

        MovimientoFinanciero.objects.create(
            tipo=tipo,
            categoria=categoria,
            monto=monto,
            descripcion=f"{tipo.capitalize()} - {categoria}",
            fecha=fecha.date(),
            usuario=admin,
        )
        movimientos_creados += 1

    print(f"   {movimientos_creados} movimientos financieros creados")

    # ============================================================
    # 8. RESUMEN FINAL
    # ============================================================
    print("\n" + "="*70)
    print("DATOS HISTORICOS GENERADOS EXITOSAMENTE")
    print("="*70)
    print(f"\nResumen:")
    print(f"  - Clientes: {clientes_creados}")
    print(f"  - Pedidos: {pedidos_creados}")
    print(f"  - Ventas: {ventas_creados}")
    print(f"  - Cupones: {cupones_creados}")
    print(f"  - Mermas: {mermas_creadas}")
    print(f"  - Compras: {compras_creadas}")
    print(f"  - Movimientos Financieros: {movimientos_creados}")
    print(f"\nTotal registros creados: {clientes_creados + pedidos_creados + ventas_creados + cupones_creados + mermas_creadas + compras_creadas + movimientos_creados}")
    print(f"\nAhora puedes ver gráficos y estadísticas reales en el dashboard.\n")


if __name__ == '__main__':
    seed_massive_data()
