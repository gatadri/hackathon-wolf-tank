# Frontend - ERP Florería

Interfaz web moderna para el sistema ERP de florería desarrollada con Next.js 16, React 19 y Tailwind CSS.

## Requisitos

- Node.js 18+
- npm o yarn

## Instalación

1. **Instalar dependencias**
```bash
npm install
```

2. **Configurar variables de entorno**
```bash
copy .env.example .env.local
```

Editar `.env.local` con la URL de tu API backend.

3. **Ejecutar en desarrollo**
```bash
npm run dev
```

La aplicación estará disponible en `http://localhost:3000`

## Credenciales por defecto

- **Email:** admin@floreria.com
- **Password:** admin123

## Características

### Autenticación
- Login con JWT
- Refresh token automático
- Protección de rutas
- Gestión de sesión persistente

### Dashboard Principal
- KPIs en tiempo real
- Ventas del día y mes
- Ganancias mensuales
- Alertas de stock bajo
- Pedidos pendientes
- Clientes nuevos

### Módulos Implementados

1. **Dashboard** - Métricas y KPIs en tiempo real
2. **Ventas** - Listado de ventas y POS
3. **Clientes** - CRM y gestión de clientes
4. **Inventario** - Productos y control de stock
5. **Pedidos** - Calendario y pedidos programados
6. **Cupones** - Sistema de fidelización
7. **Proveedores** - Gestión de proveedores
8. **Reportes** - Análisis y reportes avanzados

### Tecnologías

- **Next.js 16** - Framework React con App Router
- **React 19** - Biblioteca UI
- **TypeScript** - Tipado estático
- **Tailwind CSS 4** - Estilos utility-first
- **Axios** - Cliente HTTP
- **Zustand** - Gestión de estado
- **React Hot Toast** - Notificaciones

## Estructura del Proyecto

```
frontend/
├── src/
│   ├── app/              # Páginas (App Router)
│   │   ├── dashboard/    # Dashboard principal
│   │   ├── ventas/       # Módulo de ventas
│   │   ├── clientes/     # Módulo de clientes
│   │   ├── inventario/   # Módulo de inventario
│   │   ├── pedidos/      # Módulo de pedidos
│   │   ├── cupones/      # Módulo de cupones
│   │   ├── proveedores/  # Módulo de proveedores
│   │   ├── reportes/     # Módulo de reportes
│   │   └── login/        # Página de login
│   ├── components/       # Componentes reutilizables
│   │   └── Layout.tsx    # Layout principal con sidebar
│   ├── lib/              # Utilidades
│   │   └── api.ts        # Cliente API con interceptors
│   └── store/            # Estado global
│       └── authStore.ts  # Store de autenticación
├── public/               # Archivos estáticos
└── package.json
```

## Scripts Disponibles

```bash
# Desarrollo
npm run dev

# Build para producción
npm run build

# Ejecutar en producción
npm start

# Linting
npm run lint
```

## Características de UI

- **Diseño Moderno** - Interfaz limpia y profesional
- **Responsive** - Adaptable a todos los dispositivos
- **Sidebar Colapsable** - Navegación intuitiva
- **Gradientes** - Colores vibrantes (rosa/púrpura)
- **Animaciones** - Transiciones suaves
- **Notificaciones** - Toast notifications
- **Loading States** - Indicadores de carga

## Próximas Mejoras

- [ ] Formularios completos para crear/editar
- [ ] Módulo POS completo
- [ ] Calendario interactivo
- [ ] Gráficos con Recharts
- [ ] Exportación de reportes (PDF/Excel)
- [ ] Búsqueda y filtros avanzados
- [ ] Modo oscuro
- [ ] Notificaciones en tiempo real

## Conexión con Backend

El frontend se conecta al backend Django a través de la API REST. Asegúrate de que el backend esté corriendo en `http://localhost:8000` o actualiza la variable `NEXT_PUBLIC_API_URL` en `.env.local`.
