# ¿Quiénes se van? Un dashboard para entender la rotación de personal

[![Abrir en Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://PEGA-AQUI-TU-LINK.streamlit.app)

> Convertí mi análisis de datos de la Tarea 3 en un tablero que cualquiera puede explorar con unos clics, aunque nunca haya estudiado estadística.

### 👉 [Pruébalo aquí: https://PEGA-AQUI-TU-LINK.streamlit.app](https://PEGA-AQUI-TU-LINK.streamlit.app)

![Vista general del dashboard](captura_dashboard.png)

---

## De qué trata

Cuando una persona renuncia, la empresa pierde experiencia y gasta tiempo y dinero en reemplazarla. Por eso me hice una pregunta sencilla: **¿qué tienen en común las personas que dejan la empresa?** Este proyecto intenta responderla con datos, y mostrar la respuesta de forma que la entienda un gerente y no solo un analista.

Trabajé con el conjunto de datos **IBM HR Analytics**, un archivo de ejemplo publicado en Kaggle con 1.470 empleados y 35 columnas (edad, departamento, cargo, ingreso mensual, si se fue o se quedó, entre otras). Lo elegí porque trae una columna clara para estudiar la salida de personal (`Attrition`) y mezcla números y categorías, lo que permite comparar grupos. No son datos de una empresa real.

En la Tarea 3 escribí mi análisis para mi profesor, con términos técnicos. Aquí lo reescribí para otra persona: un tomador de decisiones. Por eso hay filtros, gráficos que cambian al instante y frases en lenguaje común.

## Qué puedes hacer en el dashboard

Con los filtros de la izquierda (estado del empleado, departamento, edad e ingreso mensual) todo lo que ves se actualiza.

| Sección | Qué encuentras |
|---|---|
| 1. Exploración de datos | Tabla de empleados y cuatro cifras clave: cuántos hay, ingreso promedio, qué tan distintos son los sueldos (desviación estándar) y qué porcentaje se fue |
| 2. Visualizaciones | Cuatro gráficos: cuántos se fueron, ingreso según estado, ingreso por edad, y edad e ingreso juntos |
| 3. Validación estadística | Una prueba que responde si la diferencia de ingresos entre quienes se fueron y quienes se quedaron es real o casualidad, explicada sin jerga |
| 4. Hallazgos | Qué analicé, qué encontré, qué significa y qué recomendaría |

## Lo que encontré

1. **Se fue el 16,1 % de los empleados** (237 de 1.470).
2. **Quienes se fueron ganaban menos:** 4.787 al mes en promedio frente a 6.833 de quienes se quedaron. La diferencia es demasiado grande para ser casualidad.
3. **Entre los sueldos más bajos se fue casi 1 de cada 3** (29,3 %); en los demás grupos de ingreso, entre 10 % y 14 %.
4. **Los más jóvenes se fueron más:** 25,9 % entre los de 18 a 30 años, frente a 8,9 % entre los de 37 a 43.
5. **Son pistas, no causas:** el sueldo, la edad y el tipo de cargo van muy mezclados, y con estos datos no se puede saber cuál pesa más.

## Lo que estos datos NO dicen

- No dicen **por qué** se fue cada persona: no hay encuestas de salida ni opiniones sobre el ambiente de trabajo.
- No tienen fechas, así que no se puede ver cómo cambia la rotación con el tiempo.
- El archivo no indica la moneda de los ingresos, por eso las cifras se muestran sin símbolo.

## Corre el dashboard en tu computador

Necesitas tener [Python 3](https://www.python.org/downloads/) instalado.

1. Descarga este repositorio: botón verde **Code → Download ZIP**, y descomprime la carpeta.
2. Abre una terminal dentro de esa carpeta.
3. Instala las librerías:
   ```bash
   pip install -r requirements.txt
   ```
4. Inicia el dashboard:
   ```bash
   streamlit run app.py
   ```
5. Se abrirá en tu navegador. Si no, entra a `http://localhost:8501`.

Si la terminal dice que no reconoce `streamlit`, prueba con `python -m streamlit run app.py` (en Windows, `py -m streamlit run app.py`).

## Qué hay en este repositorio

```
├── app.py                                  # el código del dashboard
├── WA_Fn-UseC_-HR-Employee-Attrition.csv   # los datos (deben llamarse exactamente así)
├── requirements.txt                        # librerías necesarias
├── captura_dashboard.png                   # imagen del dashboard funcionando
└── README.md                               # este documento
```

## Transparencia sobre el uso de IA

Usé inteligencia artificial como apoyo para generar el código base y revisar la redacción. Cada uso, lo que acepté, lo que cambié y lo que aprendí quedó documentado en mi notebook de la Tarea 4.

## Autora

**Angye Katherine Melo Díaz**
Programación para el análisis de datos (203008069) · Grupo 45
Especialización en Ciencia de Datos y Analítica
Universidad Nacional Abierta y a Distancia (UNAD)
7 de diciembre de 2026
