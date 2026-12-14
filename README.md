1. Descripción del programa
1.1. Descripción general
El Sistema de recomendación de prácticas agrícolas para caficultores es una aplicación web desarrollada con el propósito de apoyar a los productores de café en la toma de decisiones relacionadas con el manejo, mantenimiento y mejoramiento de sus cultivos.
El programa utiliza técnicas de inteligencia artificial, aprendizaje automático (Machine Learning) y reglas agronómicas para analizar las características de una finca cafetera y generar recomendaciones que permitan identificar posibles problemas en los cultivos, especialmente los relacionados con la roya y la broca del café, así como estimar la productividad esperada.

El sistema busca facilitar el trabajo de los caficultores mediante una herramienta tecnológica que transforma los datos de sus fincas en información útil para la planificación de actividades agrícolas. De esta manera, el productor puede conocer las condiciones actuales de su cultivo, identificar factores que pueden afectar su rendimiento y recibir sugerencias sobre las prácticas agrícolas que debería implementar.

La aplicación está diseñada para ser utilizada desde un navegador web, por lo que no requiere que el usuario tenga conocimientos avanzados de programación o informática. Su interfaz permite ingresar manualmente la información de una finca o cargar archivos de Excel y CSV para analizar varias fincas simultáneamente.

Una vez procesada la información, el programa presenta los resultados mediante indicadores, diagnósticos, gráficos, tablas y planes de acción organizados según su nivel de prioridad.

1.2. Objetivo principal del programa
El objetivo principal del sistema es proporcionar a los caficultores una herramienta de apoyo para la toma de decisiones agrícolas, mediante el análisis de las características del cultivo, las condiciones del suelo, las variables climáticas y las prácticas de manejo utilizadas en cada finca.

A partir de esta información, el programa busca:
- Identificar el nivel de riesgo de aparición de la roya y la broca.
- Estimar la productividad del cultivo de café en kilogramos de pergamino seco por hectárea al año.
- Identificar los factores que pueden aumentar o disminuir los riesgos fitosanitarios.
- Evaluar las condiciones generales del cultivo y del suelo.
- Generar recomendaciones agrícolas específicas para cada finca.
- Organizar las actividades agrícolas según su nivel de prioridad y tiempo de ejecución.
- Facilitar la comparación entre diferentes fincas cafeteras.
- Permitir la simulación de cambios en las prácticas agrícolas para observar sus posibles efectos.

1.3. Procedimiento general de funcionamiento
El funcionamiento del programa se desarrolla mediante una secuencia de procedimientos que permiten transformar los datos ingresados por el usuario en recomendaciones agrícolas.
Procedimiento 1. Ingreso de información de la finca
El usuario debe proporcionar los datos necesarios para caracterizar su finca. Estos datos corresponden a tres grupos principales:

A. Información del cultivo
- Variedad de café.
- Altitud sobre el nivel del mar.
- Edad del cultivo.
- Densidad de plantas por hectárea.
- Porcentaje de sombra.
B. Información del suelo
- Nivel de pH.
- Porcentaje de materia orgánica.
- Concentración de fósforo.
- Concentración de potasio.
C. Información climática y de manejo
- Cantidad de lluvia anual.
- Temperatura media.
- Humedad relativa.
- Cantidad de fertilizante aplicado por hectárea al año.
Esta información constituye la base para realizar el análisis y determinar las condiciones en las que se encuentra el cultivo.

Procedimiento 2. Validación y procesamiento de los datos
Después de ingresar la información, el sistema verifica que los datos sean válidos y que cumplan con los formatos y condiciones establecidos.
Cuando el usuario ingresa información mediante un archivo Excel o CSV, el programa comprueba que las columnas requeridas estén presentes y que no existan registros incompletos o inválidos.
Las filas que contienen información incorrecta o incompleta pueden ser descartadas, mientras que los valores fuera de los rangos habituales generan advertencias para que el usuario los revise.
Una vez finalizada esta validación, los datos se organizan para ser utilizados por los modelos de inteligencia artificial.

Procedimiento 3. Análisis mediante inteligencia artificial
El sistema utiliza tres modelos de aprendizaje automático para analizar las características de cada finca.
- Modelo de predicción de roya: utiliza un algoritmo Random Forest para clasificar el riesgo de aparición de roya en tres categorías: bajo, medio y alto.
- Modelo de predicción de broca: utiliza otro algoritmo Random Forest para estimar el nivel de riesgo de aparición de broca, también clasificado como bajo, medio y alto.
- Modelo de productividad: utiliza el algoritmo Gradient Boosting para estimar la producción de café en kilogramos de pergamino seco por hectárea al año.
Estos modelos analizan las relaciones entre las variables ingresadas y los patrones aprendidos durante su entrenamiento, generando resultados que permiten identificar posibles situaciones de riesgo y estimar el comportamiento productivo de la finca.

Procedimiento 4. Generación del diagnóstico agrícola
Después de obtener las predicciones, el sistema ejecuta un módulo de diagnóstico encargado de explicar los resultados.
Este módulo analiza los factores que tienen mayor influencia en el riesgo estimado de roya y broca. Para ello, compara los valores registrados en la finca con valores típicos del grupo de referencia y determina cuáles variables pueden aumentar o reducir la probabilidad de riesgo alto.


El diagnóstico presenta:
- Nivel de riesgo de roya.
- Nivel de riesgo de broca.
- Factores que aumentan los riesgos.
- Factores que reducen los riesgos.
- Comparación entre las condiciones de la finca y los valores de referencia.
- Estado de las condiciones agrícolas mediante un sistema de semáforo.
El sistema utiliza colores para facilitar la interpretación de los resultados: verde para condiciones adecuadas, naranja para condiciones que requieren atención y rojo para condiciones críticas.

Procedimiento 5. Generación de recomendaciones agrícolas

Una vez realizado el diagnóstico, el programa utiliza un conjunto de reglas agronómicas para generar recomendaciones adaptadas a las condiciones identificadas.

Cada recomendación contiene cinco elementos principales:
1. Prioridad: indica si la actividad es de prioridad alta, media o baja.
2. Qué hacer: describe la práctica agrícola que debe realizarse.
3. Cómo hacerlo: presenta los pasos necesarios para ejecutar la actividad.
4. Cuándo hacerlo: establece el momento más adecuado para realizarla.
5. Por qué hacerlo: explica la razón de la recomendación y su relación con las condiciones de la finca.
Entre las recomendaciones que puede generar el programa se encuentran la corrección de la acidez del suelo, el mejoramiento de la fertilización, la vigilancia de la roya, el control de la broca y la planificación de la renovación de cultivos envejecidos.

Procedimiento 6. Presentación de resultados

Finalmente, el programa presenta los resultados en una interfaz organizada en diferentes secciones.

El usuario puede consultar los indicadores generales, revisar los diagnósticos, analizar los gráficos, visualizar el plan de acción, utilizar el simulador y consultar el historial de las evaluaciones realizadas durante la sesión.

También puede descargar reportes con la información procesada para conservarlos o compartirlos con técnicos agrícolas y otros responsables del manejo de la finca.

1.4. Funcionalidades principales del programa
El sistema cuenta con las siguientes funcionalidades:
A. Registro y análisis de una finca
Permite ingresar manualmente la información de una finca mediante un formulario dividido en tres bloques: cultivo, suelo, clima y manejo.

Después de completar los campos, el usuario selecciona la opción Generar recomendaciones, con lo cual se inicia el procesamiento de la información y se generan los resultados correspondientes.
B. Carga y procesamiento de múltiples fincas
Permite cargar archivos en formato CSV o Excel para analizar varias fincas en una sola operación.

El programa proporciona plantillas descargables para facilitar el registro de la información. También valida las columnas, identifica registros incompletos y genera advertencias cuando encuentra valores que requieren revisión.

Esta funcionalidad resulta especialmente útil para técnicos agrícolas, asociaciones de productores y organizaciones que necesitan evaluar grupos de caficultores.
C. Predicción del riesgo de roya
Esta funcionalidad permite estimar la probabilidad de que una finca presente condiciones asociadas con un riesgo alto de roya.

El sistema analiza variables como la variedad del café, la humedad relativa, las precipitaciones, la temperatura y otras características de la finca.

El resultado se presenta mediante tres niveles: bajo, medio y alto, acompañado de una explicación de los factores que influyen en la predicción.
D. Predicción del riesgo de broca
Permite identificar las condiciones de la finca que pueden estar relacionadas con un mayor riesgo de presencia de broca.

El sistema procesa las variables registradas y genera una clasificación del riesgo. Cuando identifica un riesgo alto, puede recomendar actividades de vigilancia, recolección y repase, así como la medición del nivel de infestación.
E. Estimación de la productividad
El programa utiliza un modelo de inteligencia artificial para estimar la productividad del cultivo.

El resultado se expresa en kilogramos de café pergamino seco por hectárea al año. Esta estimación permite al productor tener una referencia sobre el comportamiento productivo esperado de su finca.
F. Diagnóstico explicativo
Esta funcionalidad permite conocer por qué el sistema genera determinados resultados.

No se limita a mostrar si el riesgo es alto, medio o bajo, sino que identifica los factores que más influyen en las predicciones.

También presenta gráficos de barras, explicaciones individuales y tablas comparativas que permiten comprender mejor las condiciones del cultivo.
G. Plan de acción agrícola
Genera un conjunto de recomendaciones organizadas según su prioridad y plazo de ejecución.

Las actividades se clasifican en los siguientes periodos:
- Ahora: entre una y dos semanas.
- Este mes.
- Próxima temporada de lluvias.
- Planificar: entre seis y doce meses.
- Seguimiento continuo.
De esta manera, el caficultor puede identificar cuáles actividades debe realizar inmediatamente y cuáles requieren una planificación a mediano o largo plazo.
H. Visualización de gráficos e indicadores
El programa presenta diferentes recursos gráficos que facilitan la interpretación de los resultados.

Entre ellos se encuentran:
- Gráficos de distribución de los niveles de riesgo.
- Gráficos de factores que influyen en las predicciones.
- Diagramas de radar para evaluar las condiciones de la finca.
- Comparaciones con otras fincas.
- Gráficos de productividad.
- Comparaciones de productividad según la variedad de café.
Estos recursos permiten interpretar la información de una manera más sencilla y visual.
I. Simulador de escenarios agrícolas
El sistema incorpora un simulador que permite modificar determinadas variables para observar cómo podrían cambiar las predicciones.

El usuario puede realizar modificaciones en aspectos como:
- Cantidad de fertilizante aplicado.
- Porcentaje de sombra.
- Nivel de pH del suelo.
- Variedad de café.
Después de modificar estos valores, el programa vuelve a calcular las predicciones y permite comparar los resultados con el escenario inicial.

Esta funcionalidad ayuda a explorar diferentes alternativas de manejo antes de tomar decisiones sobre el cultivo.
J. Historial de consultas
Permite consultar las evaluaciones realizadas durante la sesión actual.

El usuario puede comparar diferentes escenarios, revisar los resultados anteriores y descargar el historial en formato CSV.

También puede eliminar los registros de la sesión cuando lo considere necesario.

Es importante señalar que el historial es temporal: los datos no se conservan cuando se cierra o se recarga la aplicación.
K. Generación y descarga de reportes
El programa permite descargar reportes con la información de las fincas evaluadas.

Los reportes incluyen los datos registrados, los resultados de las predicciones, el diagnóstico y las recomendaciones agrícolas.

En el análisis individual se puede descargar un reporte completo en formato TXT, mientras que en el procesamiento por lotes se pueden descargar los resultados en CSV o Excel.

1.5. Ejemplos de recomendaciones generadas por el sistema
El programa utiliza reglas agronómicas para relacionar las condiciones detectadas con posibles acciones de manejo.

Algunos ejemplos son:
Condición identificada	Recomendación generada	Plazo
pH inferior a 4,8	Corregir la acidez mediante cal agrícola, según análisis de suelo.	Este mes
Fertilización inferior a 300 kg/ha	Mejorar el programa de fertilización mediante aplicaciones programadas.	Próxima temporada de lluvias
Riesgo alto de roya	Vigilar mensualmente el porcentaje de hojas afectadas y realizar controles oportunos.	1 a 2 semanas
Riesgo alto de roya y variedad susceptible	Planificar la renovación mediante siembra con una variedad resistente.	6 a 12 meses
Riesgo alto de broca	Implementar la estrategia Re-Re: recolección, repase y medición de infestación.	1 a 2 semanas
Cultivo con siete años o más	Evaluar la renovación del cultivo por lotes.	6 a 12 meses

Las recomendaciones son orientativas y deben validarse con un profesional de agronomía o con las orientaciones técnicas de Cenicafé antes de implementarse en campo.

1.6. Tecnologías utilizadas en el desarrollo
El programa fue desarrollado utilizando diferentes herramientas tecnológicas que permiten realizar el procesamiento de datos, entrenar los modelos de inteligencia artificial y presentar los resultados al usuario.
Tecnología	Función dentro del programa
Python	Lenguaje principal de programación.
Streamlit	Desarrollo de la interfaz web y presentación de resultados.
Pandas	Lectura, organización y procesamiento de datos.
NumPy	Operaciones numéricas y manejo de variables.
Scikit-learn	Desarrollo, entrenamiento y evaluación de los modelos de Machine Learning.
Matplotlib	Generación de gráficos y visualizaciones.
Openpyxl	Lectura y escritura de archivos Excel.
Joblib	Almacenamiento y recuperación de los modelos entrenados.


1.7. Arquitectura funcional del programa
El sistema está organizado en tres capas principales:

1. Capa de presentación

Corresponde a la interfaz que utiliza el caficultor para interactuar con el programa. Permite ingresar información, cargar archivos, consultar resultados, visualizar gráficos y descargar reportes.

2. Capa de lógica y procesamiento

Es la encargada de validar los datos, ejecutar los modelos de inteligencia artificial, realizar los diagnósticos y generar las recomendaciones agrícolas mediante reglas establecidas.

3. Capa de datos y modelos

Contiene los datos utilizados para entrenar los modelos y los archivos donde se almacenan los algoritmos previamente entrenados.

Esta organización permite separar la interfaz, los procesos de análisis y los recursos de información, facilitando el mantenimiento y la ampliación del sistema.

1.8. Alcance y limitaciones del programa
El sistema constituye un prototipo funcional de recomendación de prácticas agrícolas para caficultores. Actualmente permite realizar análisis individuales y grupales, generar predicciones, explicar resultados y proponer planes de acción.

Sin embargo, es importante considerar algunas limitaciones:
- Los modelos de inteligencia artificial fueron entrenados con un conjunto de 2.000 fincas de datos sintéticos, no con registros reales de productores.
- Las predicciones demuestran el funcionamiento técnico del sistema, pero todavía no representan una validación de precisión en condiciones reales de campo.
- Las recomendaciones agrícolas son orientativas y requieren validación por parte de profesionales especializados.
- La aplicación funciona actualmente en un computador y está pensada para un uso moderado.
- No cuenta con almacenamiento permanente de la información de los usuarios.
- No dispone todavía de una versión móvil optimizada ni de funcionamiento sin conexión a internet.
Como trabajo futuro, se contempla incorporar datos reales de fincas cafeteras, implementar una base de datos, permitir el acceso simultáneo de múltiples usuarios, integrar información climática por ubicación y desarrollar nuevos modelos de diagnóstico.
1.9. Beneficios esperados del programa
La implementación de este sistema ofrece diferentes beneficios para los productores de café y las organizaciones dedicadas al acompañamiento técnico del sector cafetero.

Entre los principales beneficios se destacan:
1. Mejor toma de decisiones: proporciona información organizada para orientar las actividades agrícolas.
2. Detección preventiva de riesgos: permite identificar condiciones relacionadas con posibles problemas de roya y broca.
3. Optimización de prácticas agrícolas: facilita la identificación de aspectos del suelo y del manejo que requieren atención.
4. Planificación de actividades: organiza las recomendaciones según su importancia y momento de ejecución.
5. Aprovechamiento de la inteligencia artificial: utiliza modelos de aprendizaje automático para analizar diferentes variables del cultivo.
6. Facilidad de uso: presenta los resultados mediante una interfaz gráfica, indicadores y explicaciones en lenguaje sencillo.
7. Análisis de múltiples fincas: permite evaluar grupos de productores mediante archivos Excel o CSV.
8. Apoyo al acompañamiento técnico: facilita a los extensionistas y profesionales agrícolas la identificación de fincas que requieren mayor atención.

1.10. Conclusión
El Sistema de recomendación de prácticas agrícolas para caficultores representa una solución tecnológica orientada a fortalecer la gestión y el manejo de los cultivos de café mediante el uso de inteligencia artificial y reglas agronómicas.

Su principal aporte consiste en integrar la predicción de riesgos fitosanitarios, la estimación de productividad, el diagnóstico de las condiciones de la finca y la generación de recomendaciones agrícolas dentro de una misma aplicación.

De esta manera, el sistema transforma los datos proporcionados por el productor en información comprensible y acciones organizadas, facilitando la identificación de problemas y la planificación de actividades para mejorar el manejo del cultivo.

Aunque actualmente se encuentra en una etapa de prototipo y requiere validación con datos reales, constituye una base tecnológica que puede evolucionar hacia una herramienta de apoyo para caficultores, asociaciones y técnicos agrícolas.
