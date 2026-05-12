╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    DATOS PARA PRUEBAS - RESUMEN COMPLETO                  ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝


┌─ SCRIPTS CREADOS ─────────────────────────────────────────────────────────┐
│                                                                            │
│  backend/preview_data.py                                                  │
│  └─ Previsualiza datos SIN insertarlos                                    │
│     Comando: python manage.py shell < preview_data.py                    │
│                                                                            │
│  backend/seed_detailed_data.py                                            │
│  └─ Inserta datos específicos (RECOMENDADO PRIMERO)                       │
│     Comando: python manage.py shell < seed_detailed_data.py              │
│     Crea: 5 clientes, 3 pedidos, 3 ventas, 5 cupones, etc.              │
│                                                                            │
│  backend/seed_massive_data.py                                             │
│  └─ Inserta 760 registros masivos (para gráficos)                         │
│     Comando: python manage.py shell < seed_massive_data.py               │
│     Crea: 50 clientes, 100 pedidos, 150 ventas, 120 cupones, etc.       │
│                                                                            │
│  backend/verify_data.py                                                   │
│  └─ Verifica todos los datos insertados                                   │
│     Comando: python manage.py shell < verify_data.py                     │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘


┌─ FLUJO RECOMENDADO ───────────────────────────────────────────────────────┐
│                                                                            │
│  1. Preparar la BD                                                         │
│     $ cd backend                                                           │
│     $ python manage.py migrate                                            │
│     $ python manage.py runscript init_db                                  │
│                                                                            │
│  2. Previsualizar (Opcional)                                              │
│     $ python manage.py shell < preview_data.py                           │
│                                                                            │
│  3. Insertar datos específicos                                            │
│     $ python manage.py shell < seed_detailed_data.py                     │
│                                                                            │
│  4. Insertar datos masivos (Opcional)                                     │
│     $ python manage.py shell < seed_massive_data.py                      │
│                                                                            │
│  5. Verificar datos                                                        │
│     $ python manage.py shell < verify_data.py                            │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘


┌─ DATOS CREADOS ───────────────────────────────────────────────────────────┐
│                                                                            │
│  Tabla                    │ Cantidad │ Descripción                        │
│  ─────────────────────────┼──────────┼────────────────────────────────── │
│  Usuarios                 │    3     │ admin, vendedor, cajero            │
│  Clientes                 │   55     │ 5 específicos + 50 adicionales     │
│  Productos                │   25     │ Flores y arreglos                  │
│  Categorías               │   10     │ Tipos de flores                    │
│  Proveedores              │    5     │ Proveedores de flores              │
│  Pedidos                  │  100     │ Distribuidos en 6 meses            │
│  Ventas                   │  150     │ Con detalles de productos          │
│  Cupones                  │  120     │ 60% usados, 40% disponibles        │
│  Mermas                   │   80     │ Con diferentes motivos             │
│  Compras                  │   60     │ Con detalles de productos          │
│  Movimientos Financieros  │  200     │ 60% ingresos, 40% egresos         │
│  ─────────────────────────┼──────────┼────────────────────────────────── │
│  TOTAL                    │  ~810    │ Registros en la BD                 │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘


┌─ CARACTERÍSTICAS ─────────────────────────────────────────────────────────┐
│                                                                            │
│  ✓ Todos los datos están relacionados correctamente (FK/PK)              │
│  ✓ Las fechas están distribuidas en los últimos 6 meses                  │
│  ✓ Los montos son realistas para una florería                            │
│  ✓ Los estados son variados (pedidos entregados, pendientes, etc.)       │
│  ✓ Los cupones tienen 60% usados y 40% disponibles                       │
│  ✓ Los movimientos financieros tienen 60% ingresos y 40% egresos         │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘


┌─ VERIFICAR DATOS ─────────────────────────────────────────────────────────┐
│                                                                            │
│  Django Admin:                                                             │
│  http://localhost:8000/admin                                              │
│                                                                            │
│  API:                                                                      │
│  http://localhost:8000/api/clientes/                                      │
│  http://localhost:8000/api/ventas/                                        │
│  http://localhost:8000/api/pedidos/                                       │
│  http://localhost:8000/api/cupones/                                       │
│  http://localhost:8000/api/movimientos-financieros/                       │
│                                                                            │
│  Shell:                                                                    │
│  $ python manage.py shell                                                 │
│  >>> from apps.clientes.models import Cliente                             │
│  >>> Cliente.objects.count()                                              │
│  55                                                                        │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘


┌─ DOCUMENTACIÓN ───────────────────────────────────────────────────────────┐
│                                                                            │
│  DATOS_GENERADOS.md          - Resumen completo                           │
│  DATOS_PARA_PRUEBAS.md       - Guía completa en español                   │
│  backend/SEED_DATA_README.md - Documentación técnica                      │
│  backend/QUICK_START.txt     - Guía rápida visual                         │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘


┌─ LIMPIAR DATOS ───────────────────────────────────────────────────────────┐
│                                                                            │
│  Eliminar TODO:                                                            │
│  $ python manage.py flush                                                 │
│                                                                            │
│  Eliminar solo clientes:                                                  │
│  $ python manage.py shell                                                 │
│  >>> from apps.clientes.models import Cliente                             │
│  >>> Cliente.objects.all().delete()                                       │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘


┌─ TROUBLESHOOTING ─────────────────────────────────────────────────────────┐
│                                                                            │
│  Error: "Usuarios no encontrados"                                         │
│  → Ejecuta: python manage.py runscript init_db                            │
│                                                                            │
│  Error: "Tabla no existe"                                                 │
│  → Ejecuta: python manage.py migrate                                      │
│                                                                            │
│  Error: "Relación FK no existe"                                           │
│  → Verifica que init_db.py haya sido ejecutado                            │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘


╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║  RESUMEN: He creado 4 scripts Python que generan ~810 registros con       ║
║  todas las relaciones FK/PK correctas. Los datos están distribuidos en    ║
║  los últimos 6 meses y son realistas para una florería.                   ║
║                                                                            ║
║  ¡Listo para usar!                                                        ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
