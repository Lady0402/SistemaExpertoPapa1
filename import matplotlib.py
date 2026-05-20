import numpy as np
import matplotlib.pyplot as plt

# Datos
v1 = 56  # km/h (ya con reducción del 30%)
v2 = 100 # km/h
ventaja = 1.33  # km

# Tiempo (en horas)
t = np.linspace(0, 0.1, 100)  # rango de tiempo

# Posiciones
d1 = ventaja + v1 * t
d2 = v2 * t

# Punto de alcance
t_alcance = ventaja / (v2 - v1)
d_alcance = v2 * t_alcance

# Gráfica
plt.figure()
plt.plot(t, d1, label="Vehículo 1 (V1)")
plt.plot(t, d2, label="Vehículo 2 (V2)")

# Punto de intersección
plt.scatter(t_alcance, d_alcance)
plt.text(t_alcance, d_alcance, "  Punto de alcance")

# Etiquetas
plt.xlabel("Tiempo (horas)")
plt.ylabel("Distancia (km)")
plt.title("Alcance de V2 a V1")
plt.legend()
plt.grid()

plt.show()import numpy as np
import matplotlib.pyplot as plt

# Datos
v1 = 56  # km/h (ya con reducción del 30%)
v2 = 100 # km/h
ventaja = 1.33  # km

# Tiempo (en horas)
t = np.linspace(0, 0.1, 100)  # rango de tiempo

# Posiciones
d1 = ventaja + v1 * t
d2 = v2 * t

# Punto de alcance
t_alcance = ventaja / (v2 - v1)
d_alcance = v2 * t_alcance

# Gráfica
plt.figure()
plt.plot(t, d1, label="Vehículo 1 (V1)")
plt.plot(t, d2, label="Vehículo 2 (V2)")

# Punto de intersección
plt.scatter(t_alcance, d_alcance)
plt.text(t_alcance, d_alcance, "  Punto de alcance")

# Etiquetas
plt.xlabel("Tiempo (horas)")
plt.ylabel("Distancia (km)")
plt.title("Alcance de V2 a V1")
plt.legend()
plt.grid()

plt.show()import numpy as np
import matplotlib.pyplot as plt

# Datos
v1 = 56  # km/h (ya con reducción del 30%)
v2 = 100 # km/h
ventaja = 1.33  # km

# Tiempo (en horas)
t = np.linspace(0, 0.1, 100)  # rango de tiempo

# Posiciones
d1 = ventaja + v1 * t
d2 = v2 * t

# Punto de alcance
t_alcance = ventaja / (v2 - v1)
d_alcance = v2 * t_alcance

# Gráfica
plt.figure()
plt.plot(t, d1, label="Vehículo 1 (V1)")
plt.plot(t, d2, label="Vehículo 2 (V2)")

# Punto de intersección
plt.scatter(t_alcance, d_alcance)
plt.text(t_alcance, d_alcance, "  Punto de alcance")

# Etiquetas
plt.xlabel("Tiempo (horas)")
plt.ylabel("Distancia (km)")
plt.title("Alcance de V2 a V1")
plt.legend()
plt.grid()

plt.show()v