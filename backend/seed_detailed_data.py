"""
Script para generar datos detallados y específicos
Muestra exactamente qué se está insertando en cada tabla
Útil para verificar que las relaciones FK/PK funcionan correctamente
"""
import os
import django
from datetime import datetime, timedelta, date
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.authentication.models import Usuario
from apps.clientes.models import Cliente, ClienteFechaImportante
from apps.inventario.models import Producto
from apps.ventas.models import Venta, DetalleVenta, Pago
from apps.pedidos.models import Pedido
from apps.cupones.models import Cupon
from apps.mermas.models import Merma
from apps.proveedores.models import Proveedor, Compra, DetalleCompra
from apps.contabilidad.models import MovimientoFinanciero
from django.utils import timezone


def seed_detailed_data():
    print("\n" + "="*80)
    print("GENERANDO DATOS DETALLADOS Y ESPECÍFICOS")
    print("="*80)

    # Obtener usuarios
    admin = Usuario.objects.filter(email='admin@floreria.com').first()
    vendedor = Usuario.objects.filter(email='vendedor@floreria.com').first()
    cajero = Usuario.objects.filter(email='cajero@floreria.com').first()

    if not all([admin, vendedor, cajero]):
        print("ERROR: Usuarios no encontrados. Ejecuta init_db.py primero")
        return

    # Obtener datos base
    productos = list(Producto.objects.all())
    proveedores = list(Proveedor.objects.all())

    if not all([productos, proveedores]):
        print("ERROR: Productos o proveedores no encontrados")
        return

    hoy = timezone.now()

    # ============================================================
    # 1. CREAR CLIENTES ESPECÍFICOS
    # ============================================================
    print("\n[1] CLIENTES ESPECÍFICOS")
    print("-" * 80)

    clientes_data = [
        {
            'nombre': 'María García López',
            'telefono': '987654321',
            'email': 'maria.garcia@email.com',
            'direccion': 'Av. Principal 123, Lima',
            'notas': 'Cliente VIP - Compra frecuente'
        },
        {
            'nombre': 'Juan Pérez Rodríguez',
            'telefono': '987654322',
            'email': 'juan.perez@email.com',
            'direccion': 'Calle Secundaria 456, Lima',
            'notas': 'Prefiere rosas rojas'
        },
        {
            'nombre': 'Ana Martínez Sánchez',
            'telefono': '987654323',
            'email': 'ana.martinez@email.com',
            'direccion': 'Jr. Flores 789, Lima',
            'notas': 'Compra para eventos'
        },
        {
            'nombre': 'Carlos López Fernández',
            'telefono': '987654324',
            'email': 'carlos.lopez@email.com',
            'direccion': 'Av. Comercial 321, Lima',
            'notas': 'Cliente nuevo'
        },
        {
            'nombre': 'Rosa Díaz Morales',
            'telefono': '987654325',
            'email': 'rosa.diaz@email.com',
            'direccion': 'Calle Flores 654, Lima',
            'notas': 'Compra mensual'
        },
    ]

    clientes_creados = []
    for data in clientes_data:
        cliente, created = Cliente.objects.get_or_create(
            telefono=data['telefono'],
            defaults=data
        )
        clientes_creados.append(cliente)
        status = "CREADO" if created else "EXISTENTE"
        print(f"  {status}: {cliente.nombre} (ID: {cliente.id}, Tel: {cliente.telefono})")

        # Agregar fechas importantes
        if random.random() < 0.7:
            fecha_importante = ClienteFechaImportante.objects.create(
                cliente=cliente,
                tipo_fecha='cumpleanos',
                fecha=date(2024, 3, 15),
                descripcion='Cumpleaños'
            )
            print(f"    └─ Fecha importante: {fecha_importante.tipo_fecha} - {fecha_importante.fecha}")

    import random

    # ============================================================
    # 2. CREAR PEDIDOS ESPECÍFICOS
    # ============================================================
    print("\n[2] PEDIDOS ESPECÍFICOS")
    print("-" * 80)

    pedidos_data = [
        {
            'cliente': clientes_creados[0],
            'fecha_entrega': (hoy + timedelta(days=3)).date(),
            'hora_entrega': '14:30',
            'estado': 'entregado',
            'descripcion': 'Ramo de 12 rosas rojas para aniversario',
            'adelanto': Decimal('100'),
            'total': Decimal('250'),
        },
        {
            'cliente': clientes_creados[1],
            'fecha_entrega': (hoy + timedelta(days=5)).date(),
            'hora_entrega': '10:00',
            'estado': 'pendiente',
            'descripcion': 'Arreglo floral mixto para cumpleaños',
            'adelanto': Decimal('150'),
            'total': Decimal('350'),
        },
        {
            'cliente': clientes_creados[2],
            'fecha_entrega': (hoy + timedelta(days=7)).date(),
            'hora_entrega': '16:00',
            'estado': 'preparacion',
            'descripcion': 'Bouquet de girasoles y lirios',
            'adelanto': Decimal('0'),
            'total': Decimal('200'),
        },
    ]

    pedidos_creados = []
    for data in pedidos_data:
        pedido = Pedido.objects.create(
            usuario_registro=admin,
            **data
        )
        pedidos_creados.append(pedido)
        print(f"  CREADO: Pedido #{pedido.id}")
        print(f"    Cliente: {pedido.cliente.nombre}")
        print(f"    Estado: {pedido.estado}")
        print(f"    Fecha entrega: {pedido.fecha_entrega} a las {pedido.hora_entrega}")
        print(f"    Total: S/ {pedido.total}")

    # ============================================================
    # 3. CREAR VENTAS ESPECÍFICAS
    # ============================================================
    print("\n[3] VENTAS ESPECÍFICAS")
    print("-" * 80)

    ventas_creadas = []
    for i, cliente in enumerate(clientes_creados[:3]):
        venta = Venta.objects.create(
            cliente=cliente,
            vendedor=vendedor if i % 2 == 0 else cajero,
            estado='completado',
            descuento=Decimal('10'),
            subtotal=Decimal('200'),
            total=Decimal('190'),
        )
        ventas_creadas.append(venta)

        # Agregar productos a la venta
        for j in range(2):
            prod = productos[j % len(productos)]
            detalle = DetalleVenta.objects.create(
                venta=venta,
                producto=prod,
                cantidad=2,
                precio_unitario=Decimal('95')
            )
            print(f"  CREADO: Venta #{venta.id}")
            print(f"    Cliente: {venta.cliente.nombre}")
            print(f"    Producto: {detalle.producto.nombre} x{detalle.cantidad}")
            print(f"    Precio unitario: S/ {detalle.precio_unitario}")

        # Crear pago
        pago = Pago.objects.create(
            venta=venta,
            metodo='efectivo',
            monto=venta.total
        )
        print(f"    Pago: {pago.metodo} - S/ {pago.monto}")

    # ============================================================
    # 4. CREAR CUPONES ESPECÍFICOS
    # ============================================================
    print("\n[4] CUPONES ESPECÍFICOS")
    print("-" * 80)

    cupones_creados = []
    for i, cliente in enumerate(clientes_creados):
        cupon = Cupon.objects.create(
            codigo=Cupon.generar_codigo(),
            cliente=cliente,
            descuento=Decimal(str(10 + i * 5)),
            fecha_expiracion=(hoy + timedelta(days=30)).date(),
            usado=i < 2,  # Los primeros 2 están usados
        )
        cupones_creados.append(cupon)

        if cupon.usado:
            cupon.fecha_uso = hoy - timedelta(days=5)
            cupon.save()

        status = "USADO" if cupon.usado else "DISPONIBLE"
        print(f"  {status}: Cupón {cupon.codigo}")
        print(f"    Cliente: {cupon.cliente.nombre}")
        print(f"    Descuento: S/ {cupon.descuento}")
        print(f"    Expira: {cupon.fecha_expiracion}")
        if cupon.usado:
            print(f"    Usado: {cupon.fecha_uso}")

    # ============================================================
    # 5. CREAR MERMAS ESPECÍFICAS
    # ============================================================
    print("\n[5] MERMAS ESPECÍFICAS")
    print("-" * 80)

    mermas_data = [
        {
            'producto': productos[0],
            'cantidad': 5,
            'motivo': 'marchito',
            'descripcion': 'Flores marchitas por falta de agua',
            'costo_estimado': Decimal('50'),
        },
        {
            'producto': productos[1],
            'cantidad': 3,
            'motivo': 'roto',
            'descripcion': 'Producto dañado en transporte',
            'costo_estimado': Decimal('30'),
        },
        {
            'producto': productos[2],
            'cantidad': 10,
            'motivo': 'sobrante',
            'descripcion': 'Stock sobrante de promoción',
            'costo_estimado': Decimal('100'),
        },
    ]

    for data in mermas_data:
        merma = Merma.objects.create(
            usuario=admin,
            fecha=hoy.date(),
            **data
        )
        print(f"  CREADO: Merma #{merma.id}")
        print(f"    Producto: {merma.producto.nombre}")
        print(f"    Cantidad: {merma.cantidad}")
        print(f"    Motivo: {merma.motivo}")
        print(f"    Costo estimado: S/ {merma.costo_estimado}")

    # ============================================================
    # 6. CREAR COMPRAS ESPECÍFICAS
    # ============================================================
    print("\n[6] COMPRAS ESPECÍFICAS")
    print("-" * 80)

    for i in range(2):
        proveedor = proveedores[i % len(proveedores)]
        compra = Compra.objects.create(
            proveedor=proveedor,
            usuario=admin,
            fecha=hoy.date(),
            total=Decimal('0'),
        )

        # Agregar detalles de compra
        total_compra = Decimal('0')
        for j in range(3):
            prod = productos[j % len(productos)]
            detalle = DetalleCompra.objects.create(
                compra=compra,
                producto=prod,
                cantidad=20,
                costo=Decimal('25')
            )
            total_compra += detalle.cantidad * detalle.costo

        compra.total = total_compra
        compra.save()

        print(f"  CREADO: Compra #{compra.id}")
        print(f"    Proveedor: {compra.proveedor.nombre}")
        print(f"    Total: S/ {compra.total}")

    # ============================================================
    # 7. CREAR MOVIMIENTOS FINANCIEROS ESPECÍFICOS
    # ============================================================
    print("\n[7] MOVIMIENTOS FINANCIEROS ESPECÍFICOS")
    print("-" * 80)

    movimientos_data = [
        {
            'tipo': 'ingreso',
            'categoria': 'venta',
            'monto': Decimal('500'),
            'descripcion': 'Venta de ramos - Día 1',
        },
        {
            'tipo': 'ingreso',
            'categoria': 'venta',
            'monto': Decimal('750'),
            'descripcion': 'Venta de arreglos - Día 2',
        },
        {
            'tipo': 'egreso',
            'categoria': 'compra',
            'monto': Decimal('300'),
            'descripcion': 'Compra de flores al proveedor A',
        },
        {
            'tipo': 'egreso',
            'categoria': 'alquiler',
            'monto': Decimal('1000'),
            'descripcion': 'Alquiler de local - Mes actual',
        },
        {
            'tipo': 'egreso',
            'categoria': 'salario',
            'monto': Decimal('2000'),
            'descripcion': 'Salario de empleados',
        },
    ]

    for data in movimientos_data:
        movimiento = MovimientoFinanciero.objects.create(
            usuario=admin,
            fecha=hoy.date(),
            **data
        )
        print(f"  CREADO: Movimiento #{movimiento.id}")
        print(f"    Tipo: {movimiento.tipo.upper()}")
        print(f"    Categoría: {movimiento.categoria}")
        print(f"    Monto: S/ {movimiento.monto}")
        print(f"    Descripción: {movimiento.descripcion}")

    # ============================================================
    # RESUMEN FINAL
    # ============================================================
    print("\n" + "="*80)
    print("DATOS DETALLADOS GENERADOS EXITOSAMENTE")
    print("="*80)
    print(f"\nResumen:")
    print(f"  - Clientes: {len(clientes_creados)}")
    print(f"  - Pedidos: {len(pedidos_creados)}")
    print(f"  - Ventas: {len(ventas_creadas)}")
    print(f"  - Cupones: {len(cupones_creados)}")
    print(f"  - Mermas: {len(mermas_data)}")
    print(f"  - Compras: 2")
    print(f"  - Movimientos Financieros: {len(movimientos_data)}")
    print(f"\nTodos los datos están relacionados correctamente con FK/PK.\n")


if __name__ == '__main__':
    seed_detailed_data()
