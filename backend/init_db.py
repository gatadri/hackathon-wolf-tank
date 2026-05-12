"""
Script para inicializar la base de datos con datos completos de ejemplo
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.authentication.models import Rol, Usuario
from apps.clientes.models import Cliente, ClienteFechaImportante
from apps.inventario.models import Categoria, Producto, Receta, RecetaDetalle
from apps.pedidos.models import Pedido, FechaEspecial
from apps.proveedores.models import Proveedor, Compra, DetalleCompra
from apps.contabilidad.models import MovimientoFinanciero
from apps.cupones.models import Cupon
from datetime import date, timedelta, time
from django.utils import timezone
from decimal import Decimal


def init_database():
    print("=" * 60)
    print("INICIALIZANDO BASE DE DATOS - ERP FLORERIA")
    print("=" * 60)

    # ============================================================
    # 1. ROLES
    # ============================================================
    print("\n[1/10] Creando roles...")
    rol_admin, _ = Rol.objects.get_or_create(nombre='administrador', defaults={'descripcion': 'Acceso total al sistema'})
    rol_vendedor, _ = Rol.objects.get_or_create(nombre='vendedor', defaults={'descripcion': 'Acceso a ventas, clientes y pedidos'})
    rol_cajero, _ = Rol.objects.get_or_create(nombre='cajero', defaults={'descripcion': 'Acceso a ventas y pagos'})
    print(f"   Roles: administrador, vendedor, cajero")

    # ============================================================
    # 2. USUARIOS
    # ============================================================
    print("\n[2/10] Creando usuarios...")
    
    if not Usuario.objects.filter(email='admin@floreria.com').exists():
        admin = Usuario.objects.create_superuser(email='admin@floreria.com', password='admin123', nombre='Carlos Mendoza', rol=rol_admin)
    else:
        admin = Usuario.objects.get(email='admin@floreria.com')

    if not Usuario.objects.filter(email='vendedor@floreria.com').exists():
        vendedor = Usuario.objects.create_user(email='vendedor@floreria.com', password='vendedor123', nombre='Maria Lopez', rol=rol_vendedor, activo=True)
    else:
        vendedor = Usuario.objects.get(email='vendedor@floreria.com')

    if not Usuario.objects.filter(email='cajero@floreria.com').exists():
        cajero = Usuario.objects.create_user(email='cajero@floreria.com', password='cajero123', nombre='Juan Perez', rol=rol_cajero, activo=True)
    else:
        cajero = Usuario.objects.get(email='cajero@floreria.com')

    print(f"   admin@floreria.com / admin123")
    print(f"   vendedor@floreria.com / vendedor123")
    print(f"   cajero@floreria.com / cajero123")

    # ============================================================
    # 3. CATEGORIAS
    # ============================================================
    print("\n[3/10] Creando categorias...")
    categorias_data = [
        ('Flores', 'materia_prima', 'Flores frescas de todo tipo'),
        ('Papeles', 'materia_prima', 'Papeles decorativos y de envoltura'),
        ('Cintas', 'materia_prima', 'Cintas, lazos y accesorios'),
        ('Cajas', 'materia_prima', 'Cajas para regalos y arreglos'),
        ('Globos', 'materia_prima', 'Globos decorativos'),
        ('Chocolates', 'materia_prima', 'Chocolates y dulces'),
        ('Peluches', 'materia_prima', 'Peluches y munecos'),
        ('Arreglos', 'producto_terminado', 'Arreglos florales'),
        ('Bouquets', 'producto_terminado', 'Ramos de flores'),
        ('Cajas Sorpresa', 'producto_terminado', 'Cajas con regalos personalizados'),
    ]
    
    categorias = {}
    for nombre, tipo, desc in categorias_data:
        cat, _ = Categoria.objects.get_or_create(nombre=nombre, tipo=tipo, defaults={'descripcion': desc})
        categorias[nombre] = cat
    
    print(f"   {len(categorias_data)} categorias creadas")

    # ============================================================
    # 4. PRODUCTOS
    # ============================================================
    print("\n[4/10] Creando productos...")
    productos_data = [
        # Flores (materia prima)
        ('FL-001', 'Rosa Roja', categorias['Flores'], 200, 50, 'unidad', True, 2.50, 5.00, 7),
        ('FL-002', 'Rosa Blanca', categorias['Flores'], 150, 40, 'unidad', True, 2.50, 5.00, 7),
        ('FL-003', 'Rosa Rosada', categorias['Flores'], 120, 30, 'unidad', True, 2.80, 5.50, 7),
        ('FL-004', 'Girasol', categorias['Flores'], 80, 20, 'unidad', True, 3.00, 6.00, 5),
        ('FL-005', 'Lirio Blanco', categorias['Flores'], 60, 15, 'unidad', True, 4.00, 8.00, 5),
        ('FL-006', 'Tulipan', categorias['Flores'], 50, 15, 'unidad', True, 5.00, 10.00, 4),
        ('FL-007', 'Clavel Rojo', categorias['Flores'], 100, 25, 'unidad', True, 1.50, 3.50, 7),
        ('FL-008', 'Orquidea', categorias['Flores'], 30, 10, 'unidad', True, 12.00, 25.00, 14),
        ('FL-009', 'Margarita', categorias['Flores'], 90, 20, 'unidad', True, 1.00, 2.50, 5),
        ('FL-010', 'Hortensia', categorias['Flores'], 40, 10, 'unidad', True, 8.00, 15.00, 7),
        # Papeles
        ('PP-001', 'Papel Coreano Rosa', categorias['Papeles'], 100, 20, 'unidad', False, 3.00, 6.00, None),
        ('PP-002', 'Papel Coreano Blanco', categorias['Papeles'], 80, 20, 'unidad', False, 3.00, 6.00, None),
        ('PP-003', 'Papel Kraft', categorias['Papeles'], 150, 30, 'unidad', False, 1.50, 3.00, None),
        ('PP-004', 'Papel Celofan', categorias['Papeles'], 200, 40, 'unidad', False, 0.80, 2.00, None),
        # Cintas
        ('CN-001', 'Cinta Raso Roja', categorias['Cintas'], 50, 10, 'metro', False, 1.00, 2.50, None),
        ('CN-002', 'Cinta Raso Dorada', categorias['Cintas'], 40, 10, 'metro', False, 1.50, 3.00, None),
        ('CN-003', 'Lazo Grande', categorias['Cintas'], 30, 10, 'unidad', False, 3.00, 6.00, None),
        # Cajas
        ('CJ-001', 'Caja Corazon Roja', categorias['Cajas'], 25, 5, 'unidad', False, 8.00, 15.00, None),
        ('CJ-002', 'Caja Rectangular Negra', categorias['Cajas'], 30, 8, 'unidad', False, 6.00, 12.00, None),
        ('CJ-003', 'Caja Cilindrica', categorias['Cajas'], 20, 5, 'unidad', False, 10.00, 18.00, None),
        # Globos
        ('GL-001', 'Globo Metalico Corazon', categorias['Globos'], 50, 15, 'unidad', False, 3.00, 7.00, None),
        ('GL-002', 'Globo Burbuja', categorias['Globos'], 30, 10, 'unidad', False, 5.00, 12.00, None),
        ('GL-003', 'Globo Latex (paq 50)', categorias['Globos'], 20, 5, 'paquete', False, 8.00, 15.00, None),
        # Chocolates
        ('CH-001', 'Ferrero Rocher x16', categorias['Chocolates'], 15, 5, 'unidad', True, 25.00, 45.00, 180),
        ('CH-002', 'Bombones Surtidos', categorias['Chocolates'], 20, 5, 'unidad', True, 15.00, 30.00, 90),
        ('CH-003', 'Barra Chocolate Premium', categorias['Chocolates'], 30, 10, 'unidad', True, 8.00, 15.00, 120),
        # Peluches
        ('PL-001', 'Oso Peluche Grande', categorias['Peluches'], 10, 3, 'unidad', False, 20.00, 45.00, None),
        ('PL-002', 'Oso Peluche Mediano', categorias['Peluches'], 15, 5, 'unidad', False, 12.00, 28.00, None),
        ('PL-003', 'Corazon Peluche', categorias['Peluches'], 20, 5, 'unidad', False, 8.00, 18.00, None),
        # Productos terminados
        ('AR-001', 'Ramo Premium 24 Rosas', categorias['Bouquets'], 0, 0, 'unidad', False, 0, 120.00, None),
        ('AR-002', 'Ramo Clasico 12 Rosas', categorias['Bouquets'], 0, 0, 'unidad', False, 0, 65.00, None),
        ('AR-003', 'Bouquet Girasoles', categorias['Bouquets'], 0, 0, 'unidad', False, 0, 80.00, None),
        ('AR-004', 'Arreglo Caja Corazon', categorias['Arreglos'], 0, 0, 'unidad', False, 0, 150.00, None),
        ('AR-005', 'Caja Sorpresa Romantica', categorias['Cajas Sorpresa'], 0, 0, 'unidad', False, 0, 180.00, None),
        ('AR-006', 'Arreglo Orquidea Premium', categorias['Arreglos'], 0, 0, 'unidad', False, 0, 200.00, None),
    ]

    productos = {}
    for codigo, nombre, cat, stock, stock_min, unidad, perecible, p_compra, p_venta, vida_util in productos_data:
        prod, _ = Producto.objects.get_or_create(
            codigo=codigo,
            defaults={
                'nombre': nombre, 'categoria': cat, 'stock_actual': stock,
                'stock_minimo': stock_min, 'unidad': unidad, 'perecible': perecible,
                'precio_compra': Decimal(str(p_compra)), 'precio_venta': Decimal(str(p_venta)),
                'dias_vida_util': vida_util, 'tiene_receta': codigo.startswith('AR'),
            }
        )
        productos[codigo] = prod

    print(f"   {len(productos_data)} productos creados")

    # ============================================================
    # 5. RECETAS (BOM)
    # ============================================================
    print("\n[5/10] Creando recetas/BOM...")
    
    recetas_data = [
        ('AR-001', 'Ramo Premium 24 Rosas', [('FL-001', 24), ('PP-001', 2), ('CN-001', 2), ('CN-003', 1)]),
        ('AR-002', 'Ramo Clasico 12 Rosas', [('FL-001', 12), ('PP-003', 1), ('CN-001', 1)]),
        ('AR-003', 'Bouquet Girasoles', [('FL-004', 6), ('FL-009', 10), ('PP-002', 1), ('CN-002', 1)]),
        ('AR-004', 'Arreglo Caja Corazon', [('FL-001', 18), ('FL-002', 6), ('CJ-001', 1), ('CN-002', 1)]),
        ('AR-005', 'Caja Sorpresa Romantica', [('FL-001', 12), ('CH-001', 1), ('PL-002', 1), ('CJ-002', 1), ('GL-001', 1)]),
        ('AR-006', 'Arreglo Orquidea Premium', [('FL-008', 3), ('CJ-003', 1), ('CN-002', 2)]),
    ]

    for prod_codigo, nombre, materiales in recetas_data:
        producto = productos[prod_codigo]
        receta, _ = Receta.objects.get_or_create(producto=producto, defaults={'nombre': nombre})
        for mat_codigo, cantidad in materiales:
            RecetaDetalle.objects.get_or_create(
                receta=receta, producto_material=productos[mat_codigo],
                defaults={'cantidad': cantidad}
            )

    print(f"   {len(recetas_data)} recetas creadas")

    # ============================================================
    # 6. CLIENTES
    # ============================================================
    print("\n[6/10] Creando clientes...")
    clientes_data = [
        ('Ana Garcia Torres', '987654321', 'ana.garcia@gmail.com', 'Av. Larco 456, Miraflores', 'Cliente frecuente, prefiere rosas rojas'),
        ('Roberto Silva Mendez', '976543210', 'roberto.silva@hotmail.com', 'Jr. Union 789, Lima', 'Compra para su esposa cada mes'),
        ('Carmen Flores Diaz', '965432109', 'carmen.flores@gmail.com', 'Calle Los Olivos 123, San Isidro', 'Le gustan los arreglos grandes'),
        ('Luis Martinez Ruiz', '954321098', 'luis.martinez@outlook.com', 'Av. Javier Prado 1500, La Molina', 'Empresario, compra para eventos'),
        ('Patricia Vargas Luna', '943210987', 'patricia.vargas@gmail.com', 'Jr. Cusco 234, Lince', 'Prefiere girasoles'),
        ('Diego Ramirez Castro', '932109876', 'diego.ramirez@gmail.com', 'Av. Brasil 567, Jesus Maria', 'Compra para aniversarios'),
        ('Sofia Herrera Paz', '921098765', 'sofia.herrera@yahoo.com', 'Calle Roma 890, San Borja', 'Cliente VIP, pedidos grandes'),
        ('Fernando Torres Vega', '910987654', 'fernando.torres@gmail.com', 'Av. Arequipa 1234, Lince', 'Compra chocolates y flores'),
        ('Valentina Cruz Rios', '909876543', 'valentina.cruz@gmail.com', 'Jr. Lampa 456, Centro', 'Le gustan las orquideas'),
        ('Andres Morales Soto', '998765432', 'andres.morales@gmail.com', 'Av. Salaverry 789, Magdalena', 'Pedidos corporativos'),
        ('Isabella Rojas Pena', '987654320', 'isabella.rojas@gmail.com', 'Calle Las Flores 321, Surco', 'Cumpleanos en febrero'),
        ('Miguel Angel Diaz', '976543211', 'miguel.diaz@gmail.com', 'Av. Primavera 654, Surco', 'Compra mensual para oficina'),
        ('Lucia Fernandez Gil', '965432108', 'lucia.fernandez@gmail.com', 'Jr. Huallaga 987, Centro', 'Prefiere tulipanes'),
        ('Ricardo Gomez Paz', '954321097', 'ricardo.gomez@outlook.com', 'Av. Colonial 1111, Callao', 'Eventos empresariales'),
        ('Camila Ortiz Luna', '943210986', 'camila.ortiz@gmail.com', 'Calle Schell 222, Miraflores', 'Aniversario en marzo'),
    ]

    clientes = []
    for nombre, tel, email, dir, notas in clientes_data:
        cliente, _ = Cliente.objects.get_or_create(
            nombre=nombre, telefono=tel,
            defaults={'email': email, 'direccion': dir, 'notas': notas}
        )
        clientes.append(cliente)

    print(f"   {len(clientes_data)} clientes creados")

    # Fechas importantes de clientes
    fechas_clientes = [
        (clientes[0], 'cumpleanos', date(1990, 3, 15), 'Cumpleanos de Ana'),
        (clientes[0], 'aniversario', date(2015, 6, 20), 'Aniversario de bodas'),
        (clientes[1], 'cumpleanos', date(1985, 8, 10), 'Cumpleanos de Roberto'),
        (clientes[1], 'aniversario', date(2010, 2, 14), 'Aniversario con esposa'),
        (clientes[2], 'cumpleanos', date(1992, 12, 5), 'Cumpleanos de Carmen'),
        (clientes[5], 'aniversario', date(2018, 9, 1), 'Aniversario de Diego'),
        (clientes[6], 'cumpleanos', date(1988, 4, 22), 'Cumpleanos de Sofia'),
        (clientes[10], 'cumpleanos', date(1995, 2, 28), 'Cumpleanos de Isabella'),
        (clientes[14], 'aniversario', date(2020, 3, 8), 'Aniversario de Camila'),
    ]

    for cliente, tipo, fecha, desc in fechas_clientes:
        ClienteFechaImportante.objects.get_or_create(
            cliente=cliente, tipo_fecha=tipo, fecha=fecha,
            defaults={'descripcion': desc}
        )

    print(f"   {len(fechas_clientes)} fechas importantes creadas")

    # ============================================================
    # 7. PROVEEDORES
    # ============================================================
    print("\n[7/10] Creando proveedores...")
    proveedores_data = [
        ('Flores del Sur SAC', '01-4567890', 'ventas@floresdelsur.com', 'Av. La Marina 2500, San Miguel', 'Pedro Gutierrez'),
        ('Importaciones Florales Peru', '01-3456789', 'compras@importflorales.com', 'Jr. Amazonas 1800, Breña', 'Rosa Mendez'),
        ('Papelera Nacional', '01-2345678', 'pedidos@papeleranacional.com', 'Av. Argentina 3200, Callao', 'Carlos Vega'),
        ('Dulces y Chocolates SAC', '01-5678901', 'ventas@dulceschocolates.com', 'Calle Los Pinos 450, Ate', 'Maria Sanchez'),
        ('Globos y Fiestas EIRL', '01-6789012', 'info@globosyfiestas.com', 'Av. Grau 890, La Victoria', 'Jorge Quispe'),
        ('Peluches Import', '01-7890123', 'ventas@peluchesimport.com', 'Jr. Gamarra 1200, La Victoria', 'Ana Torres'),
    ]

    proveedores = []
    for nombre, tel, email, dir, contacto in proveedores_data:
        prov, _ = Proveedor.objects.get_or_create(
            nombre=nombre,
            defaults={'telefono': tel, 'email': email, 'direccion': dir, 'contacto': contacto}
        )
        proveedores.append(prov)

    print(f"   {len(proveedores_data)} proveedores creados")

    # ============================================================
    # 8. FECHAS ESPECIALES
    # ============================================================
    print("\n[8/10] Creando fechas especiales...")
    hoy = date.today()
    year = hoy.year
    
    fechas_especiales_data = [
        ('Dia de San Valentin', date(year, 2, 14), 'Dia del amor y la amistad', '#FF0000'),
        ('Dia de la Mujer', date(year, 3, 8), 'Dia internacional de la mujer', '#FF69B4'),
        ('Dia de la Madre', date(year, 5, 12), 'Segundo domingo de mayo', '#FF1493'),
        ('Dia del Padre', date(year, 6, 16), 'Tercer domingo de junio', '#4169E1'),
        ('Fiestas Patrias', date(year, 7, 28), 'Aniversario de independencia', '#DC143C'),
        ('Dia de la Amistad', date(year, 7, 30), 'Dia del amigo', '#FF8C00'),
        ('Halloween', date(year, 10, 31), 'Noche de brujas', '#FF4500'),
        ('Navidad', date(year, 12, 25), 'Navidad', '#228B22'),
        ('Ano Nuevo', date(year, 12, 31), 'Fin de ano', '#FFD700'),
    ]

    for nombre, fecha, desc, color in fechas_especiales_data:
        FechaEspecial.objects.get_or_create(nombre=nombre, defaults={'fecha': fecha, 'descripcion': desc, 'color': color})

    print(f"   {len(fechas_especiales_data)} fechas especiales creadas")

    # ============================================================
    # 9. PEDIDOS
    # ============================================================
    print("\n[9/10] Creando pedidos...")
    pedidos_data = [
        (clientes[0], hoy + timedelta(days=2), time(10, 0), 'pendiente', 'Ramo de 24 rosas rojas con chocolates', clientes[0].direccion, 50, 170),
        (clientes[1], hoy + timedelta(days=1), time(14, 30), 'preparacion', 'Arreglo caja corazon para aniversario', 'Av. Javier Prado 500, San Isidro', 80, 150),
        (clientes[2], hoy + timedelta(days=5), time(9, 0), 'pendiente', 'Bouquet de girasoles grande', clientes[2].direccion, 0, 80),
        (clientes[3], hoy + timedelta(days=3), time(11, 0), 'pendiente', '5 arreglos para evento corporativo', 'Hotel Marriott, Miraflores', 200, 600),
        (clientes[5], hoy - timedelta(days=1), time(16, 0), 'entregado', 'Caja sorpresa romantica', clientes[5].direccion, 100, 180),
        (clientes[6], hoy + timedelta(days=7), time(12, 0), 'pendiente', 'Arreglo orquidea premium + peluche', clientes[6].direccion, 100, 245),
        (clientes[8], hoy + timedelta(days=4), time(15, 0), 'pendiente', '2 ramos clasicos de 12 rosas', 'Jr. Lampa 456, Centro', 0, 130),
    ]

    for cliente, fecha, hora, estado, desc, dir, adelanto, total in pedidos_data:
        Pedido.objects.get_or_create(
            cliente=cliente, fecha_entrega=fecha, hora_entrega=hora,
            defaults={
                'estado': estado, 'descripcion': desc, 'direccion_entrega': dir,
                'adelanto': Decimal(str(adelanto)), 'total': Decimal(str(total)),
                'usuario_registro': admin
            }
        )

    print(f"   {len(pedidos_data)} pedidos creados")

    # ============================================================
    # 10. MOVIMIENTOS FINANCIEROS
    # ============================================================
    print("\n[10/10] Creando movimientos financieros...")
    
    movimientos_data = [
        ('ingreso', 'venta', 350.00, 'Ventas del lunes', hoy - timedelta(days=6)),
        ('ingreso', 'venta', 520.00, 'Ventas del martes', hoy - timedelta(days=5)),
        ('ingreso', 'venta', 280.00, 'Ventas del miercoles', hoy - timedelta(days=4)),
        ('ingreso', 'venta', 450.00, 'Ventas del jueves', hoy - timedelta(days=3)),
        ('ingreso', 'venta', 680.00, 'Ventas del viernes', hoy - timedelta(days=2)),
        ('ingreso', 'venta', 890.00, 'Ventas del sabado', hoy - timedelta(days=1)),
        ('ingreso', 'venta', 320.00, 'Ventas de hoy', hoy),
        ('egreso', 'compra', 1200.00, 'Compra flores semana', hoy - timedelta(days=5)),
        ('egreso', 'compra', 350.00, 'Compra materiales', hoy - timedelta(days=3)),
        ('egreso', 'salario', 2500.00, 'Salario vendedora', hoy - timedelta(days=1)),
        ('egreso', 'salario', 2000.00, 'Salario cajero', hoy - timedelta(days=1)),
        ('egreso', 'alquiler', 3000.00, 'Alquiler local', hoy - timedelta(days=10)),
        ('egreso', 'servicios', 450.00, 'Luz y agua', hoy - timedelta(days=8)),
        ('egreso', 'transporte', 200.00, 'Delivery semana', hoy - timedelta(days=2)),
        ('ingreso', 'otro_ingreso', 150.00, 'Adelanto pedido corporativo', hoy - timedelta(days=1)),
    ]

    for tipo, cat, monto, desc, fecha in movimientos_data:
        MovimientoFinanciero.objects.get_or_create(
            tipo=tipo, categoria=cat, monto=Decimal(str(monto)), descripcion=desc, fecha=fecha,
            defaults={'usuario': admin}
        )

    print(f"   {len(movimientos_data)} movimientos financieros creados")

    # ============================================================
    # RESUMEN FINAL
    # ============================================================
    print("\n" + "=" * 60)
    print("BASE DE DATOS INICIALIZADA CORRECTAMENTE")
    print("=" * 60)
    print(f"\nResumen:")
    print(f"  - Roles: {Rol.objects.count()}")
    print(f"  - Usuarios: {Usuario.objects.count()}")
    print(f"  - Categorias: {Categoria.objects.count()}")
    print(f"  - Productos: {Producto.objects.count()}")
    print(f"  - Recetas: {Receta.objects.count()}")
    print(f"  - Clientes: {Cliente.objects.count()}")
    print(f"  - Proveedores: {Proveedor.objects.count()}")
    print(f"  - Pedidos: {Pedido.objects.count()}")
    print(f"  - Fechas Especiales: {FechaEspecial.objects.count()}")
    print(f"  - Movimientos Financieros: {MovimientoFinanciero.objects.count()}")
    print(f"\nCredenciales:")
    print(f"  Admin:    admin@floreria.com / admin123")
    print(f"  Vendedor: vendedor@floreria.com / vendedor123")
    print(f"  Cajero:   cajero@floreria.com / cajero123")
    print()


if __name__ == '__main__':
    init_database()
