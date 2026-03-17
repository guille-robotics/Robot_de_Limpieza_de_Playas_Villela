# 🌊 Robot Autónomo de Limpieza de Playas

<p align="center">
  <img src="assets/robot.gif" width="600"/>
</p>

Sistema robótico autónomo orientado a la limpieza de playas, diseñado para navegar de manera inteligente mediante sensores, algoritmos reactivos de navegación y una interfaz gráfica de supervisión y control.

---

## 🧠 Descripción

Este proyecto presenta el desarrollo de un robot móvil autónomo capaz de desplazarse en entornos tipo playa, detectar obstáculos y avanzar hacia zonas de trabajo de forma segura y eficiente.

A diferencia de otras aproximaciones basadas en Aprendizaje por Refuerzo, este repositorio implementa una estrategia de navegación reactiva inspirada en comportamientos tipo **Braitenberg**, permitiendo una respuesta directa del robot frente a su entorno sin necesidad de entrenamiento previo.

El sistema integra:

- Navegación autónoma reactiva
- Sensado con LiDAR
- Odometría del robot
- Arquitectura modular en ROS 2
- Interfaz gráfica para monitoreo e interacción

El objetivo es aportar al desarrollo de soluciones robóticas aplicadas a la limpieza automatizada de playas, priorizando simplicidad, robustez y operación en tiempo real.

---

## ⚙️ Tecnologías utilizadas

- ROS 2  
- Python  
- LiDAR  
- Odometría  
- Launch files en ROS 2  
- Interfaz gráfica en HTML  
- Control diferencial  

---

## 🧩 Arquitectura del sistema

El proyecto está organizado en distintos paquetes ROS 2 dentro de `src/`:

```bash
src/
├── control_robot/
├── robot_bringup/
├── robot_description/
├── robot_odometry/
└── sllidar_ros2/
```

---

### 🔹 control_robot

Contiene la lógica principal de control y navegación del robot.

Incluye:
- Algoritmo de navegación reactiva  
- Configuración del controlador  
- Interfaz gráfica  

Archivos relevantes:

```bash
src/control_robot/control_robot/algoritmo_de_navegacion.py
src/control_robot/control_robot/interfaz.html
```

---

### 🔹 robot_bringup

Contiene los launch files necesarios para iniciar el sistema completo del robot.

Archivo principal de arranque:

```bash
src/robot_bringup/launch/inicio_robot.launch.py
```

---

### 🔹 robot_description

Incluye la descripción del robot, su estructura y configuración.

---

### 🔹 robot_odometry

Gestiona la estimación de posición y movimiento del robot.

---

### 🔹 sllidar_ros2

Driver y configuración del sensor LiDAR.

---

## 🚗 Enfoque de navegación

Este sistema utiliza un enfoque de navegación reactivo, donde el robot responde directamente a la información del entorno en tiempo real.

El robot es capaz de:

- Detectar obstáculos  
- Ajustar su trayectoria  
- Evitar colisiones  
- Mantener avance autónomo  

Este enfoque permite una implementación más simple y robusta, ideal para pruebas y aplicaciones reales.

---

## 🖥️ Interfaz gráfica

El sistema incorpora una interfaz gráfica para facilitar la interacción con el robot.

Permite:

- Visualizar estado del robot  
- Supervisar comportamiento  
- Interactuar con el sistema  

Archivo:

```bash
src/control_robot/control_robot/interfaz.html
```

---

## ▶️ Ejecución del sistema

### 1. Clonar repositorio

```bash
git clone https://github.com/guille-robotics/Robot_de_Limpieza_de_Playas_Villela.git
cd Robot_de_Limpieza_de_Playas_Villela
```

---

### 2. Compilar workspace

```bash
colcon build
```

---

### 3. Cargar entorno

Linux:
```bash
source install/setup.bash
```

Windows PowerShell:
```powershell
.\install\setup.ps1
```

---

### 4. Ejecutar robot

```bash
ros2 launch robot_bringup inicio_robot.launch.py
```

---

## 📁 Estructura del repositorio

```bash
sand_rover/
├── src/
│   ├── control_robot/
│   ├── robot_bringup/
│   ├── robot_description/
│   ├── robot_odometry/
│   └── sllidar_ros2/
├── build/
├── install/
├── log/
└── .gitignore
```

---

## 🎯 Objetivos

- Desarrollar robot autónomo para limpieza de playas  
- Implementar navegación reactiva  
- Integrar sensores y control en ROS 2  
- Incorporar interfaz de usuario  
- Validar sistema en entorno real  

---

## 🚧 Estado del proyecto

En desarrollo activo.

---

## 👨‍💻 Autor

Guillermo Cid Ampuero  

---

## 📄 Licencia

Este proyecto se distribuye bajo la licencia incluida en el repositorio.