# LIMBO
Memorial interactivo situado en el Estadio Nacional, que invita a los visitantes a explorar la memoria del golpe de Estado de 1973 en Chile mediante sus propios gestos corporales, conectándolos con fotografías históricas y relatos

![proyecto](imagenes/LIMBO1.png)

## Acerca del proyecto
- **Grupo III**  
- Curso: Taller 4: Problema y concepto, DIS09221\_C07, 2026-2  
- Docentes: Carolina Pino y Felipe Roa  
- Ayudante: Santiago Gaete  
- Tema asignado: Seguridad y Deporte  
- Lugar asignado: Estadio Nacional
### Integrantes
| Nombre | GitHub | Rol |
| :---- | :---- | :---- |
| Skarlette Legal | https://github.com/skarlettelegal | Código |
| Valentina Alvarez | Valentina-Alvarez3 | Prototipo físico |
| Bruno Jara | 1bbruno | diseño gráfico |
| Sebastian Mejías | S55B | Investigación |

### Entregables

- [Video de funcionamiento](https://youtu.be/1ol-sXD4Ars)
- [Ficha tabloide](./fichas/LaminasExamen.pdf)
- [Código del proyecto](./codigo/)


## Concepto
**Memoria y contraste**
### Descripción
Es una proyeccion interactiva, que busca hacer participe al usuario y generar conciencia de los hechos ocurridos en 1973 especificameentee en el estadio nacional, entregar relatos e imagenes que viven en la historia y en eel lugar.
Qué es el proyecto y qué experiencia propone.
### Implementación
El usuario entrara en el espacio determinado para el proyecto, donde se encontrara laminas de las poses que estan disponibles, se vera el titulo "limbo" con la frase de "un pueblo sin memoria es un pueblo sin futuro", al ubicarse frente la camara se vera lo que la camara detecta, la persona se vera a si misma con los puntos que detecta mediapipe, leera las instrucciones y se toma una foto de la pose que haga el usuario, la imagen de su pose se veera al costado y se vera contrastada con una imagen del estadio nacional en 1973, mostrando la dualidad de la existencia de nosotros hora mismo y lo que paso en el lugar hace 50 años. Luego de la imagen contrastada se mostrará un relato de lo que se vivia, y finalmente se vera 
Cómo se usa, paso a paso, desde que la persona lo ve hasta que se va.
- **Input**: La cámara web entrega imágenes en vivo de la persona. El programa detecta los puntos de su cuerpo, como hombros, codos y muñecas.
 código: cap.read() y analyzer.detect(frame)
- **Procesamiento**: si hay una persona, si su pose es clara y cuál de las fotos disponibles es la más similar. También decide cuándo pasar de una etapa a otra.
 código: update_match(), pose_clara() y avanzar()
- **Output**: Suena el obturador, aparece un destello rojo (como una fotografía) y se proyecta la foto elegida con su esqueleto marcado, junto a la imagen de la persona. Después se muestran el relato junto a su titulo y luego el titulo del proyecto.
 código: play_sound(), componer() y cv2.imshow()

### Fundamentación
Nos motiva la necesidad de mantener viva la memoria histórica del golpe de Estado de 1973 en Chile, especialmente los acontecimientos ocurridos en el Estadio Nacional, espacio que fue utilizado como centro de detención y represión. Buscamos generar una conexión entre el pasado y el presente mediante una experiencia interactiva que permita a las personas acercarse a las historias de quienes vivieron este periodo. A través del reconocimiento corporal, queremos transformar el acto de recordar en una experiencia participativa, promoviendo la reflexión, la empatía y la memoria colectiva.

### Persona Usuaria Objetivo
El proyecto está dirigido principalmente a personas que transitan por el Estadio Nacional, como visitantes, asistentes a eventos deportivos, conciertos y actividades culturales. También está pensado para jóvenes y adultos interesados en conocer la historia del lugar. La experiencia busca captar la atención de quienes circulan por el recinto, invitándolos a detenerse, interactuar y descubrir las historias de las personas que fueron víctimas de la represión durante la dictadura.


## Contexto y problema
Realizamos visitas al Estadio Nacional con el propósito de observar sus espacios, recorridos y elementos que mantienen viva su memoria histórica. Durante estas visitas identificamos lugares asociados a la detención y represión durante la dictadura, como túneles, sectores interiores y espacios conmemorativos.

En nuestra primera visita, realizada un día sábado, nos encontramos con un evento deportivo en el que participaban colegios privados. Observamos que los adolescentes y sus familias estaban principalmente enfocados en las actividades deportivas, mostrando poco interés por los espacios de memoria y los acontecimientos históricos del recinto. Esto nos permitió reflexionar sobre cómo el contexto social y las distintas perspectivas de los visitantes pueden influir en la manera en que se relacionan con la historia del lugar.

También notamos un fuerte contraste entre las instalaciones deportivas y los sectores conmemorativos, ya que estos últimos presentaban señales de descuido y menor mantención. Sin embargo, sabemos que el estadio cuenta con recorridos enfocados en la memoria de la dictadura.

Además, tuvimos la oportunidad de asistir a la Noche de Museos en el Estadio Nacional, instancia en la que personas que estuvieron detenidas en el recinto compartieron sus testimonios y experiencias durante su detención. Esta actividad nos permitió acercarnos de una manera más directa y humana a los acontecimientos ocurridos en el lugar, comprendiendo la importancia de preservar y transmitir estas memorias.

A partir de esta investigación, identificamos características espaciales y sensaciones como el encierro, la tensión, la espera y la vigilancia, que nos permitieron comprender la importancia de generar una experiencia interactiva que conecte a los visitantes con la memoria histórica del recinto y contribuya a mantener vivos los relatos de quienes vivieron estos acontecimientos.

![proyecto](imagenes/INV1.png)
![proyecto](imagenes/INV2.png)
![proyecto](imagenes/INV3.png)

### Problema u oportunidad
El Estadio Nacional es un espacio que reúne dos realidades: su uso actual como recinto deportivo y cultural, y su pasado como centro de detención y represión durante la dictadura militar de 1973. Esta dualidad representa una oportunidad para acercar la memoria histórica a las personas que transitan por el lugar, ya que muchas veces su historia puede pasar desapercibida frente a las actividades cotidianas. Frente a esto, proponemos utilizar la tecnología interactiva y el reconocimiento corporal para generar un vínculo entre los visitantes y las experiencias de quienes vivieron este periodo, transformando un espacio de tránsito en un lugar de encuentro, memoria y reflexión.

### Objetivos
1. **Preservar la memoria histórica:** Dar visibilidad a las historias de las víctimas de la dictadura militar, especialmente de quienes estuvieron detenidos en el Estadio Nacional.

2. **Generar una experiencia interactiva:** Utilizar MediaPipe y el reconocimiento corporal para relacionar las posturas de los visitantes con registros fotográficos históricos, mostrando imágenes y relatos asociados.

3. **Promover la reflexión colectiva:** Transformar un espacio cotidiano de tránsito en una experiencia participativa que fomente la empatía, el diálogo y la valoración de la memoria histórica.

### Objetivos de Desarrollo Sostenible
- [**ODS 4: Educación de calidad Promueve el aprendizaje y la reflexión sobre la memoria histórica.**](https://globalgoals.org/goals/4-quality-education/). Nuestro proyecto promueve el aprendizaje y la reflexión sobre la memoria histórica fuera de la sala de clases y de un metodo común. La personas que participan de este proyecto no solo mira un archivo histórico, usan su cuerpo para acceder a la historia. Al hacer una pose, el programa le devuelve una fotografía parecida, con su relato.

- [**ODS 16: Paz, justicia e instituciones sólidas. Contribuye a mantener viva la memoria y los derechos humanos.**](https://globalgoals.org/goals/16-peace-justice-and-strong-institutions/). Limbo contribuye a mantener viva la memoria al hacer que las fotografías de un archivo vuelvan a ser vistas. La persona activa la imagen con su cuerpo, conoce su relato y puede reflexionar sobre los derechos humanos.

## Sistema
### Esquema general !!!
Actores, componentes y relaciones, igual que en la ficha tabloide.
![esquema general](./imagenes/esquema-general.png)

## Bill of materials
Componentes necesarios para el proyecto
 
| Componente | Valor o modelo | Cantidad | Precio unitario | Subtotal | Link de compra |
| :---- | :---- | :---: | ----: | ----: | :---- |
| Computador con Python | - | 1 | desde $669.990 | $669.990 | [HP Chile](https://www.hp.com/cl-es/shop/notebook-hp-omnibook-3-ai-15-fn0053la-cu9s3la.html) |
| Proyector láser |Epson Powerlite E24 3lcd Xga | 1 | $0 | $0 | [MercadoLibre ](https://www.mercadolibre.cl/proyector-epson-powerlite-e24-3lcd-xga-3600-lumen-hdmi-vga/p/MLC61382351?pdp_filters=item_id%3AMLC1784447015&from=gshop&matt_tool=36037583&matt_word=&matt_source=google&matt_campaign_id=22116391869&matt_ad_group_id=172632292239&matt_match_type=&matt_network=g&matt_device=c&matt_creative=729648297728&matt_keyword=&matt_ad_position=&matt_ad_type=pla&matt_merchant_id=735085901&matt_product_id=MLC61382351-product&matt_product_partition_id=2496398058360&matt_target_id=pla-2496398058360&cq_src=google_ads&cq_cmp=22116391869&cq_net=g&cq_plt=gp&cq_med=pla&gad_source=1&gad_campaignid=22116391869&gbraid=0AAAAADxxu6pKdP6WAagy_j4ecjmnqBwYD&gclid=CjwKCAiAt6_YBhA7EiwAeGntHAS8yJUCyN6MKXWqpuNNc3xIS_9qxJCjHD_GWvu4wxfE1iSK6t1vzhoCldUQAvD_BwE) |
| Cámara web | Linkon Full HD 1080p USB | 1 | $16.990 | $16.990 | [Falabella](https://www.falabella.com/falabella-cl/product/116003320/Webcam-Camara-Web-FullHD-1080p-USB-Microfono/116003321) |
| Cable HDMI | 1.5 metros | 1 | $5.990 | $5.990 | [CasaRoyal](https://www.casaroyal.cl/ugreen-cable-hdmi-2-0-4k-60hz-m-m-2m-blindado-negro--hd119/p?idsku=111314&srsltid=AYCX9vJm2dZj-LYyEDFNzoFUQGiiqNuXVfYTm1dScS2_BL-qKlqwlrEPTus)|
| Papel para pictogramas | Opalina Lisa en pliego 200gr (110x 77 cm) | 3 | $1490 | $4470 | [Arquipunto](https://arquipunto.cl/shop/papeleria-papeles-bond-hilado-2264/opli11077100bla-opalina-lisa-en-pliego-200gr-110x-77-cm-743) |
| Tinta china | Artel negra, 20 ml | 1 | $4.990 | $4.990 | [Artel](https://www.artel.cl/products/blister-tinta-china-negra-20ml-artel) |
| Spray Negro | Pintura Spray Negro Mate 400ml | 1 | $2290 | $2290 | [Marsella](https://www.ferreteriamarsella.cl/pintura-spray-uso-general-negro-mate-400-ml-rex-60015-rex60015---rex60015/p?idsku=3641&gad_source=1&gad_campaignid=21879740546&gbraid=0AAAAA9y7UOSwMOV8Y6ykXaxCup-fDfg3E&gclid=CjwKCAiAleTYBhA6EiwA9YSDKUr1RJ0Sc6s168yLABtgOQf54UVv6EyHazBymWQ1mRVRSH6EBcpXEBoCOioQAvD_BwE) |
| Madera Láminas | Listón de pino seco cepillado 2×2, 3,2 m | 1 | $2.651 | $2.651 | [Sodimac](https://www.sodimac.cl/sodimac-cl/b/liston-2x2) |
| Madera Estructura | Pino Seco Cepillado 2x3 3,2 mm | 2 | $3.990 | $7.980 | [Sodimac](https://www.sodimac.cl/sodimac-cl/articulo/110326673/Pino-Certificado-Seco-Cepillado-2x3-3,2-m/110326676?kid=kid=dis_goomkt_401927&gad_source=1&gad_campaignid=24343166842&gbraid=0AAAAADwvWM_QUIDjY72mWlHihuZvj_5kj&gclid=CjwKCAiAleTYBhA6EiwA9YSDKWBain8xLcwLqkLH-qcv5S_RJDbkDIYROrbG8ETsOjgNSD8E3zMzjhoCWnkQAvD_BwE)|
| Hilo de pescar | Monofilamento poseidon 100 metros| 1 | $1990 | $1990 | [DAGOWAY](https://dagoway.cl/collections/poseydon/products/hilo-de-pescar-100-metros-0-30-mm) |
| Trípode | Trípode Irm 2.10 Mts | 1 | $9990 | $9990 | [Falabella](https://www.falabella.com/falabella-cl/product/151183108/tripode-irm-2-10-mts-para-aro-de-luz-camaras-telefonos-etc/151183110?kid=shopp459fc&gclsrc=aw.ds&gad_source=1&gad_campaignid=23978710034&gbraid=0AAAAADnr5niiSpFvF8DDbFeBosIfpddoO&gclid=CjwKCAiAleTYBhA6EiwA9YSDKf-ciXCK9JTSIX7ouljnGLssGvDKre9QonWSYtsgQ0QHU0p6l-k4zRoCQNQQAvD_BwE) |
| **Total estimado** | | | | **$$727.331** | |
| **Total SIN computador** | | | | **$57.341** | |

## Software
 
### Qué corre dónde
 
| Parte | Dónde corre | Lenguaje o herramienta | Archivo |
| :---- | :---- | :---- | :---- |
| Reconocimiento de pose | computador | Python | [pose_common.py](./entregables/codigo/pose_common.py) |
| Programa principal e interfaz proyectada | computador | Python, OpenCV | [pose_app_limbo.py](./entregables/codigo/pose_app_limbo.py) |
 
### Dependencias
 
| Librería o programa | Versión | Para qué se usa |
| :---- | :---- | :---- |
| Python | 3.15.2 | Ejecutar el programa |
| OpenCV (`opencv-contrib-python`) | 5.1.0.95 | Leer la cámara, procesar imágenes y mostrar la ventana |
| MediaPipe (`mediapipe`) |  1.2.3| Detectar los puntos del cuerpo |
| NumPy (`numpy`) | 2.5.5 | Cálculos con imágenes y poses |
| Pillow (`pillow`) |  13.0.0 | Dibujar los textos |
| Librería estándar de Python (`argparse`, `winsound`, `wave`, entre otras) | incluida con Python | Opciones de ejecución, sonido y utilidades |
 
### Diagrama de flujo!!!

### Explicación del código

#### Bloque 1: Buscar la foto más parecida
```python
d = pose_distances(st.smooth, st.svis, db["norm"], db["vis"])
...
best = int(np.argmin(d))
```
&nbsp;
**Qué hace:** compara la pose de la persona con las poses del archivo y calcula una distancia para cada foto. La menor distancia indica la más parecida entre las disponibles.
**Por qué está hecho así:** se comparan puntos del cuerpo y no los píxeles de las imágenes, para centrarse en la postura más que en la ropa o el fondo. La pose se suaviza entre fotogramas para reducir saltos, y las fotos recientes se descartan para evitar repeticiones.

#### Bloque 2: Decidir si la pose es clara
```python
visible = min(vis[11], vis[12]) >= VIS_CLARA and float(np.mean(vis[[13, 14, 15, 16]])) >= VIS_CLARA
parecida = st.dist is not None and st.dist <= limite
constante = st.cur is not None and now - st.cur_since >= 0.8
return bool(visible and movimiento <= STEADY_MAX and parecida and constante)
```
&nbsp;
**Qué hace:** revisa que se vean los hombros y brazos, que la persona esté quieta, que su pose se parezca a una foto y que la coincidencia se mantenga.

**Por qué está hecho así:** evita capturar a alguien que solo va pasando o todavía se está moviendo. Si pasan 25 segundos, deja de exigir un parecido mínimo para que la persona no quede esperando por eso.

#### Bloque 3: Responder a la persona
```python
ss.preparar_foto(idx)
ss.snapshot = ss.live.copy() if ss.live is not None else np.zeros((ss.H, ss.W, 3), np.uint8)
ss.flash = 1.0
ss.play(ss.sound_path)
ir(ss, "foto", now)
```
&nbsp;
**Qué hace:** prepara la fotografía elegida, guarda la imagen de la persona, activa el destello rojo, hace sonar el obturador y pasa a la etapa de la foto.

**Por qué está hecho así:** el destello y el sonido le indican a la persona que su pose fue capturada. Guardar su imagen permite mostrarla junto a la fotografía y compararlas.

## Proceso

### Etapa inicial

En un comienzo, pensamos en desarrollar un proyecto interactivo dirigido a las personas que transitan frecuentemente por el Estadio Nacional, como patinadoras, nadadoras y otros usuarios del recinto. Nuestro concepto inicial eran las agrupaciones, entendiendo el estadio como un espacio donde las personas pueden encontrarse, compartir intereses y demostrar que forman parte de una comunidad.

Sin embargo, a medida que avanzamos en nuestra investigación, comenzamos a profundizar en la memoria histórica del lugar, sus acontecimientos y la manera en que estos conviven con la realidad actual. A partir de nuestras visitas, observamos que los espacios conmemorativos no son frecuentados habitualmente por los usuarios del estadio y que algunos de ellos se encuentran descuidados, sucios o en estado de abandono.
Esto nos llevó a cuestionar la relación que existe entre las personas y la memoria histórica del recinto. Consideramos importante visibilizar estos espacios, ya que representan acontecimientos fundamentales de nuestra historia. Para nosotras, mantener viva la memoria es también una forma de generar conciencia sobre los hechos ocurridos, reconocer a quienes fueron afectados y evitar que situaciones similares vuelvan a repetirse.

## Resultado

Logramos desarrollar un primer prototipo interactivo que nos permitió explorar las posibilidades de interacción entre las personas y el proyecto. Aunque inicialmente mantuvimos la idea de trabajar con las agrupaciones y la comunidad deportiva, posteriormente decidimos enfocar nuestra propuesta en la memoria histórica del Estadio Nacional.
A partir de este cambio, trasladamos la experiencia a un formato digital e interactivo, utilizando recursos tecnológicos para establecer una conexión entre el presente y los acontecimientos históricos del lugar. De esta manera, buscamos generar un encuentro entre los usuarios y los relatos de memoria, invitándolos a reconocer y reflexionar sobre una parte de la historia que muchas veces permanece invisibilizada.

## Conclusiones

### Distancia entre premisa y resultado

Aunque el resultado final se aleja de nuestra propuesta inicial, ambos planteamientos mantienen un elemento en común: la comunidad. Sin embargo, dejamos de abordarla desde el ámbito deportivo para enfocarnos en una comunidad construida a partir de la memoria histórica y las experiencias compartidas.
El proyecto evolucionó hacia una reflexión sobre lo ocurrido en el Estadio Nacional durante la dictadura de 1973, cuando este espacio fue utilizado como centro de detención y tortura. Buscamos acercarnos a las experiencias de quienes vivieron ese periodo, marcado por el miedo, la incertidumbre y las constantes vulneraciones a los derechos humanos.
De esta manera, el proyecto pasó de buscar una interacción entre las personas que comparten un espacio a generar una conexión entre quienes lo habitan actualmente y la memoria de quienes vivieron estos acontecimientos.

### Cosas no conseguidas

Uno de los aspectos que no logramos resolver completamente fue la correspondencia entre las poses detectadas y las imágenes proyectadas. Si bien conseguimos desarrollar la interacción y el reconocimiento corporal, todavía existen diferencias entre las posiciones del cuerpo y la respuesta visual del sistema.

### Descubrimientos al trabajar

Durante el desarrollo del proyecto aprendimos a trabajar con nuevas herramientas y lenguajes de programación, especialmente Python, ya que anteriormente habíamos trabajado principalmente con JavaScript. También profundizamos en el uso de MediaPipe para la detección de puntos corporales y faciales, además de explorar las posibilidades de la proyección como medio de interacción.
Este proceso nos permitió descubrir nuevas formas de relacionar el cuerpo, la tecnología y la memoria histórica. Nos gustaría seguir profundizando en estas herramientas, especialmente para mejorar la precisión de la interacción y ampliar las posibilidades del proyecto.
A futuro, nos gustaría llevar esta propuesta a otros espacios de memoria histórica, permitiendo que más personas puedan encontrarse con archivos, testimonios y relatos del pasado a través de experiencias interactivas. Creemos que la tecnología puede convertirse en una herramienta para acercar la memoria a las nuevas generaciones y mantener presentes historias que no deben ser olvidadas.

## Uso de IA
Se declara el uso de herramientas de inteligencia artificial durante el desarrollo del proyecto. El grupo debe comprender y poder explicar cada línea del código utilizado.

| IA | Licencia | Problema a resolver | Qué usamos o descartamos |
| :--- | :--- | :--- | :--- |
| Claude | Gratuita | Resolver dudas sobre la creación y programación del proyecto en Python. | Utilizamos Claude como apoyo para desarrollar y comprender el código. Descartamos algunas sugerencias y formatos que no se ajustaban a las necesidades del proyecto. |

### Prompts utilizados
#### Prompt 1
> Necesito desarrollar un proyecto que utilice MediaPipe para detectar los rostros de las personas. La propuesta consiste en identificar un rostro y mostrar una imagen o video de una persona que tenga características físicas similares y que haya vivido el golpe de Estado de 1973 en Chile.

Nuestro proyecto está situado en el Estadio Nacional, pero también nos gustaría ampliar su alcance para incorporar a más víctimas de este periodo histórico. Buscamos desarrollar una experiencia interactiva que permita que las personas que transitan por el recinto tomen mayor conciencia sobre su historia y sobre los acontecimientos que ocurrieron en este lugar.

Para comenzar, necesito desarrollar la programación que permita detectar los rostros y organizar una base de datos de manera estructurada. La idea es que el sistema pueda analizar las características faciales de la persona escaneada y encontrar similitudes con los rostros registrados en nuestra base de datos, para luego mostrar el contenido histórico correspondiente.

Habíamos pensado en organizar la base de datos según rangos de edad, aunque todavía no sabemos cuál sería la metodología más adecuada para realizar esta clasificación y encontrar similitudes entre los rostros.

Como sería mi primer proyecto utilizando MediaPipe y herramientas de reconocimiento facial, necesito orientación para desarrollar el sistema desde cero, tanto en la programación de la detección facial como en la organización de la base de datos y el funcionamiento de la interacción.
### Voy a armar la base del proyecto: detección con MediaPipe, base de datos ordenada y búsqueda de parecidos.

Te dejé el proyecto base con detección de rostro, base de datos ordenada y búsqueda de parecidos. No pude ejecutarlo aquí porque no tengo acceso para instalar MediaPipe, así que pruébalo en tu equipo y cuéntame si aparece algún error.

Cómo está armado

victims.json es la base de datos. Cada persona tiene id, nombre, edad, relato, foto, video opcional, fuente y un campo autorizacion. Para sumar más víctimas basta agregar un bloque.
enroll.py procesa las fotos y genera los descriptores faciales. Avisa si una foto no tiene rostro o está muy girada.
app.py abre la cámara, detecta el rostro, promedia unos 20 fotogramas frontales para mayor estabilidad y busca a la persona con rasgos más parecidos. Luego muestra su foto o video con el relato.
common.py tiene la detección con MediaPipe FaceMesh y el descriptor, que normaliza los 468 puntos del rostro por posición, inclinación y tamaño.

Sobre tus dudas técnicas

MediaPipe no "reconoce" personas. Detecta el rostro y entrega puntos de referencia, que alcanzan para un "rasgos parecidos" de carácter artístico. Si después quieres más precisión, se mantiene MediaPipe para detectar y se cambia solo la función descriptor() por un modelo de embeddings como InsightFace o ArcFace.
Edad: MediaPipe no la estima, y estimarla en el visitante es poco confiable. Lo que hice fue agrupar a cada víctima por la edad que tenía (joven, adulto, mayor) y dejar un filtro opcional con la tecla A. Con pocas personas en la base, conviene buscar en todas.
Calidad de la base: mientras más fotos frontales y con buena luz tengas, mejores serán los parecidos. Con menos de unas 20 personas, el resultado será aproximado.

Privacidad y ética

Como es un espacio público, el rostro del visitante no se guarda: solo vive en memoria durante el escaneo. Conviene avisarlo en un cartel junto a la instalación.
Usa las imágenes solo con autorización de familiares o instituciones (por ejemplo el Museo de la Memoria). enroll.py omite a quien no tenga autorizacion: true.
Cuida el lenguaje: "rasgos parecidos" funciona mejor que "eres igual a…", para que no se perciba como un juego.

Los tres registros de victims.json son marcadores de posición que debes reemplazar por los reales. Los pasos de instalación y uso están en el README.md.

¿Quieres que el siguiente paso sea mostrar las 3 coincidencias más cercanas, o armar la pantalla de inicio con información sobre el memorial?


### Uso de inteligencia artificial en el código

- [archivo](./codigo/)
  
- [pose_app_limbo.py](./codigo/pose_app_limbo.py): La IA ayudó a desarrollar el sistema de detección corporal en tiempo real, la comparación de poses y las transiciones entre pantallas. Se realizaron ajustes en la composición visual, los colores, las opacidades, los tiempos de lectura, el resaltado rojo de las personas y la repetición de fotografías.

- [pose_common.py](./codigo/pose_common.py): La IA desarrolló las funciones de detección corporal mediante MediaPipe, normalización de coordenadas y cálculo de similitud entre poses.

- [pose_editor.py](./codigo/pose_editor.py): La IA desarrolló una herramienta para editar manualmente los esqueletos detectados. Como equipo, corregimos la posición de las articulaciones, eliminamos esqueletos incorrectos y seleccionamos las personas relevantes de cada fotografía histórica.

- [pose_enroll.py](./codigo/pose_enroll.py): La IA desarrolló el sistema de registro de poses de las fotografías históricas. Se ajustó para permitir el registro de varias personas por fotografía.

- [poses.json](./codigo/poses.json): Se incorporaron los títulos y relatos históricos asociados a las fotografías seleccionadas para el proyecto.

- [poses_manual.json](./codigo/poses_manual.json): Contiene las correcciones manuales realizadas por el equipo sobre los esqueletos de las fotografías históricas.

La inteligencia artificial se utilizó como herramienta de apoyo técnico para la programación en Python y resolución de errores respecto a este lenguaje. Las decisiones conceptuales, gráficas, narrativas y de interacción fueron definidas por el equipo a través de un proceso de experimentación, evaluación y ajustes del prototipo.


## Referentes y bibliografía
### Referentes

#### Gestos no codificados: políticas corporales en un mundo hipercodificado

Fundación Palo Alto (2025). *Gestos no codificados: políticas corporales en un mundo hipercodificado*. Edificio Escoleta, Palo Alto. Propuesta temática de Albert Fuster Martí y desarrollo a cargo de Domestic Data Streamers.

Tomamos este referente por su manera de relacionar el cuerpo y los gestos con imágenes y registros del pasado. Nos interesa cómo utiliza la interacción corporal para generar una conexión entre las personas y los archivos históricos. Nos diferenciamos al enfocar esta relación en la memoria de las víctimas de la dictadura militar en Chile, específicamente en el contexto del Estadio Nacional.

#### Archivo fotográfico de Poblenou

Domestic Data Streamers (2025). *Prueba de estudio con el archivo fotográfico de Poblenou*. Marzo de 2025.

Tomamos como referencia la comparación entre posturas corporales actuales y fotografías históricas, utilizando el reconocimiento de puntos del cuerpo para identificar similitudes entre ambas imágenes. Esta metodología inspira nuestra propuesta de utilizar MediaPipe para relacionar los movimientos de los visitantes con registros fotográficos de personas que vivieron la represión durante la dictadura en Chile.

#### Instalación interactiva de reconocimiento corporal

Referencia visual de un sistema de proyección interactiva mediante cámara, proyector y reconocimiento de movimientos corporales.

Nos interesa la manera en que el cuerpo funciona como interfaz, permitiendo que los movimientos de una persona modifiquen o activen una proyección. Incorporamos esta lógica para que los visitantes puedan interactuar con imágenes históricas mediante sus propias posturas.

#### Byung-Chul Han – La desaparición de los rituales (2020)

Han, B.-C. (2020). *La desaparición de los rituales: Una topología del presente*. Herder Editorial, Barcelona. [https://herdereditorial.com/la-desaparicion-de-los-rituales-9788425444005](https://herdereditorial.com/la-desaparicion-de-los-rituales-9788425444005)

Tomamos de este referente la reflexión sobre la importancia de los rituales y la memoria colectiva como elementos que construyen identidad y mantienen unidos a los grupos sociales. Lo relacionamos con nuestro proyecto porque buscamos generar una experiencia interactiva que permita recordar y visibilizar a las víctimas de la dictadura chilena. Nos diferenciamos al llevar esta reflexión al espacio público mediante el uso de tecnología, detección facial y contenido audiovisual, transformando el recuerdo en una experiencia participativa.

![referente](./imagenes/REFERENTE.png)

### Bibliografía

- Han, B.-C. (2020). *La desaparición de los rituales: Una topología del presente*. Herder Editorial.
- Bourdieu (1978). Deporte y Clase Social Pierre Bourdieu. 
