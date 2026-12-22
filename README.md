# Asistente de gestión de mora

## Qué hace
Recibe los datos de un cliente con una cuota atrasada y genera con un modelo de IA (Claude Haiku) un mensaje de cobro. La respuesta se valida con Pydantic y se informa cuántos tokens usó, cuánto costó y cuánto tardó.
Todos los datos de ejemplo son ficticios.

## Instalación
Desde la carpeta del proyecto, en Windows:

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## Configuración
Copiar `.env.example` como `.env` y completar la clave de Anthropic:

```powershell
copy .env.example .env
```

El archivo `.env` no se sube al repositorio.

## Cómo ejecutar
Un cliente de ejemplo:

```powershell
.venv\Scripts\python src\motor.py
```

Las 5 consultas de prueba:

```powershell
.venv\Scripts\python src\medir.py
```