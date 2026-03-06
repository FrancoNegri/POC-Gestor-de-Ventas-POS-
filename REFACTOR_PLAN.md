# Plan de Refactorización - Panadería Sales Manager

Este documento detalla la estrategia para migrar la aplicación monolítica actual (`app.py` + `database.py`) a una arquitectura en capas (Layered Architecture), facilitando la escalabilidad, el mantenimiento y el testing.

## 1. Arquitectura Propuesta

Separaremos el código en tres capas principales:

1.  **Modelos (Data Layer):** Definiciones de base de datos (SQLAlchemy).
2.  **Servicios (Business Layer):** Lógica de negocio pura (cálculos, validaciones, transacciones). **No debe depender de Streamlit.**
3.  **UI (Presentation Layer):** Interfaz de usuario con Streamlit. Solo llama a los Servicios.

### Estructura de Directorios

```
panaderia/
├── src/
│   ├── __init__.py
│   ├── models/          # Entidades de BD (antiguo database.py)
│   │   ├── __init__.py
│   │   ├── base.py      # Configuración de SQLAlchemy
│   │   ├── ingredient.py
│   │   ├── product.py
│   │   ├── order.py
│   │   └── sale.py
│   ├── services/        # Lógica de Negocio
│   │   ├── __init__.py
│   │   ├── inventory_service.py  # Gestión de Ingredientes
│   │   ├── catalog_service.py    # Productos y Recetas
│   │   └── sales_service.py      # Ventas y Pedidos
│   └── ui/              # Componentes de Streamlit
│       ├── __init__.py
│       ├── dashboard.py
│       ├── products.py
│       ├── inventory.py
│       └── history.py
├── tests/               # Tests con Pytest
│   ├── conftest.py
│   ├── unit/
│   └── integration/
├── app.py               # Punto de entrada (solo orquestador)
└── database.py          # (A eliminar/migrar)
```

## 2. Pasos de Ejecución

### Fase 1: Preparación y Testing (Estado Actual)
- [x] Instalar `pytest`.
- [ ] Crear tests básicos (Smoke Tests) para asegurar que la lógica actual funciona antes de tocar nada.

### Fase 2: Capa de Datos (Models)
- [ ] Mover las clases de `database.py` a `src/models/`.
- [ ] Asegurar que la conexión a BD siga funcionando.

### Fase 3: Capa de Negocio (Services)
- [ ] Crear `InventoryService`: Mover lógica de creación/edición de ingredientes.
- [ ] Crear `CatalogService`: Mover lógica de productos, recetas y cálculo de costos.
- [ ] Crear `SalesService`: Mover lógica de pedidos, agrupación por mesas y cierre de ventas.
- [ ] **Testear cada servicio individualmente** con tests unitarios.

### Fase 4: Capa de Presentación (UI)
- [ ] Refactorizar `app.py` para que deje de llamar a `session.query` directamente.
- [ ] Inyectar los servicios en la UI.
- [ ] Dividir `app.py` en módulos más pequeños dentro de `src/ui/`.

## 3. Beneficios
- **Testabilidad:** Podremos probar si el cálculo de ganancia es correcto sin abrir el navegador.
- **Seguridad:** La lógica de "no borrar si tiene pedidos" estará en el Servicio, no en el botón de la UI (evitando errores si cambiamos la interfaz).
- **Escalabilidad:** Será fácil agregar una API REST (FastAPI) en el futuro reutilizando los mismos Servicios.
