# Sistema de Análisis Estático de Seguridad (SAST)

## 1. Qué es
Herramienta de análisis estático de código en Python diseñada para detectar de forma automática credenciales, contraseñas y claves de API expuestas en texto plano dentro del código fuente, ayudando a prevenir brechas de seguridad antes de integrar cambios al repositorio principal.

## 2. Requisitos
- Python 3.10 o superior.
- Gestor de paquetes `pip`.

## 3. Instalación
Clona el repositorio e instala las dependencias de desarrollo y pruebas en tu entorno local:
```bash
git clone [https://github.com/paulaquevedome-dev/Seminario.git](https://github.com/paulaquevedome-dev/Seminario.git)
cd Proyecto_sast
pip install pytest ruff