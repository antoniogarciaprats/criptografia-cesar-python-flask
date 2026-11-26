# Cifrado César con Python, Flask y PyCharm

## Un proyecto para comprender el algoritmo y aprender a estructurar aplicaciones

Este laboratorio reproduce el cifrado César mediante dos clases, una aplicación Flask y una interfaz HTML adaptable. La finalidad es estudiar sustitución, aritmética modular, orientación a objetos, validación y pruebas. Toda la implementación y la redacción se han elaborado para este proyecto.

El código se ha preparado para abrirse y depurarse en PyCharm. La comprobación automática se realiza con Python 3.12.14 y Flask 3.1.3. No se ha ejecutado el IDE PyCharm dentro del entorno de preparación; por eso se incluyen tanto una configuración compartida como las instrucciones manuales para configurarlo.

El cuidado de la arquitectura del programa no convierte a César en un cifrado seguro. Con un alfabeto de N letras solo existen N desplazamientos distintos, incluido el que deja el texto igual. Probar todas las claves resulta trivial. Usa el proyecto con mensajes de demostración.

## 1. Qué reproduce el programa

César sustituye cada letra por otra situada un número fijo de posiciones más adelante dentro de un alfabeto ordenado. Cuando se alcanza el final, la cuenta continúa desde el principio.

El proyecto permite elegir entre el alfabeto latino moderno de 26 letras y una variante española de 27 letras, con Ñ después de N. Esta segunda opción es una adaptación didáctica a nuestro alfabeto, no una afirmación sobre el alfabeto histórico de la Roma antigua.

La interfaz permite cifrar y descifrar. Conserva mayúsculas y minúsculas. Los puntos de código ajenos al alfabeto no se sustituyen. Por tanto, las vocales acentuadas precompuestas, ü, cifras, signos y emojis permanecen como estaban.

| Alfabeto | Clave | Entrada | Salida al cifrar |
| --- | ---: | --- | --- |
| Latino, 26 letras | 3 | Hola, mundo! | Krod, pxqgr! |
| Español, 27 letras | 3 | Hola, mundo! | Krñd, oxpgr! |
| Español, 27 letras | 1 | NÑZ nñz | ÑOA ñoa |
| Español, 27 letras | -1 | AÑO | ZNÑ |
| Español, 27 letras | 27 | Mañana | Mañana |

Cambiar el alfabeto cambia las posiciones. Es necesario usar la misma clave y el mismo alfabeto para descifrar.

## 2. La operación matemática

Asignamos a cada letra una posición x, empezando en cero. N representa el tamaño del alfabeto y k el desplazamiento.

```text
Cifrado:    E(x) = (x + k) mod N
Descifrado: D(x) = (x - k) mod N
```

En el alfabeto latino A ocupa la posición 0 y Z la 25. Con clave 3, A pasa a D. Para X, cuya posición es 23, calculamos `(23 + 3) % 26 = 0`: X pasa a A.

El operador `%` calcula el resto. Con un divisor positivo, su resultado permite mantener el índice entre 0 y N-1. Esto resuelve tanto la vuelta al principio como los desplazamientos negativos:

```python
29 % 26   # 3: dar una vuelta completa no cambia el desplazamiento efectivo.
-1 % 26   # 25: retroceder una posición equivale a avanzar 25.
27 % 27   # 0: identidad en el alfabeto español.
```

Descifrar consiste en aplicar el desplazamiento contrario. Si ciframos con k = 3, el método decrypt resta 3 internamente. El usuario vuelve a introducir 3, porque esa es la clave original. Si la clave original era -1, debe volver a utilizar -1 para descifrar.

La reversibilidad procede de la propia aritmética: sumar k y después restar k devuelve la posición original módulo N. Los símbolos ajenos al alfabeto permanecen fijos.

## 3. Organización profesional del proyecto

Cada parte tiene una responsabilidad concreta. El algoritmo no conoce HTTP ni HTML, y la vista web delega el cálculo en el objeto CaesarCipher.

| Archivo o carpeta | Responsabilidad |
| --- | --- |
| cesar/domain.py | Definición y validación de Alphabet; operaciones de CaesarCipher |
| cesar/web.py | Lectura de formulario, validación y respuesta HTTP |
| `cesar/__init__.py` | Construcción y configuración de la aplicación |
| cesar/templates/base.html | Estructura HTML compartida |
| cesar/templates/index.html | Formulario, resultado y correspondencia de alfabetos |
| cesar/templates/error.html | Explicación del error HTTP 413 |
| cesar/static/style.css | Diseño, contraste, foco visible y adaptación a móvil |
| run.py | Punto de entrada de ejecución local y depuración |
| tests/test_domain.py | Ejemplos conocidos, errores y propiedades matemáticas |
| tests/test_web.py | Comportamiento HTTP y validación de formularios |
| requirements*.txt | Dependencias directas y entorno reproducible |
| pyproject.toml | Configuración de pytest y Ruff |
| .run/Cesar_Flask.run.xml | Configuración compartida de ejecución en PyCharm |

No añadimos base de datos porque transformar un mensaje no requiere persistencia. Tampoco necesitamos una jerarquía abstracta de algoritmos para un único cifrado. La composición entre Alphabet y CaesarCipher expresa la relación necesaria de forma directa.

La factoría `create_app()` sigue el patrón documentado por Flask. Permite crear aplicaciones con configuraciones diferentes, algo que aprovechamos para probar límites de texto sin modificar una aplicación global [F1].

## 4. La clase Alphabet, paso a paso

Una instancia de Alphabet representa una secuencia ordenada de letras mayúsculas. Su atributo upper determina el orden que usa el algoritmo.

```python
LATIN = Alphabet("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
SPANISH = Alphabet("ABCDEFGHIJKLMNÑOPQRSTUVWXYZ")
```

### 4.1. Por qué utilizamos dataclass

El decorador `@dataclass(frozen=True, slots=True)` genera el constructor y otros métodos habituales. `frozen=True` impide las reasignaciones ordinarias de atributos después de construir el objeto. `slots=True` limita sus atributos a los declarados y evita un diccionario de atributos por instancia en estas clases [P1].

Esto ayuda a evitar cambios accidentales en una configuración ya validada. No ofrece ninguna protección criptográfica ni equivale a una barrera de seguridad contra código con acceso al proceso.

Con una clase tradicional escribiríamos `__init__`, asignaríamos upper y llamaríamos a una función de validación. Esa alternativa también sería correcta. Aquí dataclass reduce código repetitivo y hace visible que el objeto se define por sus datos.

### 4.2. Qué valida `__post_init__`

Dataclass llama a `__post_init__()` después de su constructor generado [P1]. Aprovechamos ese momento para comprobar el alfabeto:

1. Debe ser una cadena str.
2. Debe contener al menos dos letras.
3. Debe contener letras mayúsculas y no repetirlas.
4. Cada mayúscula debe generar exactamente una minúscula.
5. Las minúsculas deben ser únicas y no coincidir con las mayúsculas.

Estas reglas garantizan una sustitución uno a uno tanto para mayúsculas como para minúsculas. Unicode contiene casos en los que las conversiones de caja tienen particularidades. Por eso no basta con asumir que cualquier conjunto de símbolos producirá automáticamente un mapa reversible.

La expresión `len(set(self.upper)) != len(self.upper)` detecta duplicados. Un conjunto conserva elementos únicos; si su tamaño es menor que el de la cadena, alguna letra se repite. `any(...)` detecta si existe alguna conversión individual a minúsculas que ocupe más de un punto de código.

Se utiliza `TypeError` para un tipo de dato incorrecto y `ValueError` para un contenido incompatible. Así distinguimos dos causas diferentes de error.

### 4.3. Qué hacen size y rotated

`size` utiliza `@property`, de modo que podemos escribir `alphabet.size` y obtener el resultado de `len(alphabet.upper)`. Calculamos la longitud desde el dato original, evitando guardar dos atributos que podrían contradecirse.

La rotación se construye mediante dos cortes de cadena:

```python
offset = shift % self.size
return self.upper[offset:] + self.upper[:offset]
```

Con un alfabeto pequeño `ABCDE` y desplazamiento 2, el primer corte produce `CDE` y el segundo `AB`. La concatenación genera `CDEAB`. Las posiciones ya expresan la correspondencia de sustitución: A se asigna a C, B a D, etc.

Rotar el alfabeto completo una vez evita buscar de nuevo la posición de cada letra del mensaje.

## 5. La clase CaesarCipher

CaesarCipher contiene dos datos: shift, la clave original, y alphabet, el objeto Alphabet elegido. Se trata de composición: un cifrador utiliza un alfabeto.

```python
cipher = CaesarCipher(shift=3, alphabet=SPANISH)
encrypted = cipher.encrypt("Hola, mundo!")
recovered = cipher.decrypt(encrypted)

assert encrypted == "Krñd, oxpgr!"
assert recovered == "Hola, mundo!"
```

### 5.1. Las anotaciones no sustituyen a la validación

Declarar `shift: int` ayuda al editor y a las herramientas de análisis, pero no obliga por sí solo a Python a rechazar otros valores. Tampoco dataclass valida automáticamente los tipos de sus campos [P1]. Por eso añadimos comprobaciones explícitas.

Utilizamos `type(self.shift) is not int` intencionadamente. En Python bool hereda de int, de modo que `isinstance(True, int)` devuelve True. Para esta API decidimos aceptar únicamente enteros del tipo int y rechazar True y False.

En el alfabeto usamos `isinstance(..., Alphabet)` porque queremos verificar que el objeto cumple esa estructura de clase.

### 5.2. La clave original y la clave efectiva

El objeto conserva la clave original. Su propiedad effective_shift calcula `shift % alphabet.size` cuando hace falta.

Esto permite que la interfaz muestre tanto la clave introducida, por ejemplo 29, como su equivalente, 3 en el alfabeto latino. El núcleo acepta enteros Python de cualquier magnitud; la interfaz limita los valores por motivos de interacción y control de recursos.

### 5.3. Una única transformación para las dos operaciones

```python
def encrypt(self, text: str) -> str:
    return self._transform(text, self.effective_shift)


def decrypt(self, text: str) -> str:
    return self._transform(text, -self.effective_shift)
```

Los dos métodos comparten el mismo mecanismo y cambian el signo del desplazamiento. Así evitamos mantener dos implementaciones casi iguales que podrían evolucionar de manera distinta.

El prefijo `_` de `_transform` indica que se trata de un detalle interno por convención. Python no lo convierte en un método inaccesible desde fuera [P4].

## 6. La parte central: maketrans y translate

La transformación completa se reduce a estas operaciones:

```python
source = self.alphabet.upper
target = self.alphabet.rotated(shift)
table = str.maketrans(source + source.lower(), target + target.lower())
return text.translate(table)
```

Primero obtenemos las letras originales. Después generamos las letras desplazadas. A continuación concatenamos las versiones en mayúsculas y minúsculas de cada cadena. No convertimos el mensaje entero a otra caja: creamos dos grupos de correspondencias y dejamos que cada carácter mantenga su condición original.

`str.maketrans(origen, destino)` recibe dos cadenas de igual longitud y crea una tabla que relaciona cada carácter de origen con el situado en la misma posición del destino. `str.translate(tabla)` aplica ese mapa y produce una nueva cadena. Los caracteres no incluidos en la tabla permanecen como estaban [P2].

En este proyecto las correspondencias siempre son de un carácter a otro. No utilizamos entradas None que borrarían caracteres ni asignaciones a cadenas más largas. Eso mantiene la longitud y hace que el descifrado sea la transformación inversa.

### Un ejemplo mínimo independiente de Flask

```python
alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
shift = 3 % len(alphabet)
rotated = alphabet[shift:] + alphabet[:shift]
table = str.maketrans(alphabet + alphabet.lower(), rotated + rotated.lower())

print("Hola, mundo!".translate(table))  # Krod, pxqgr!
```

La tabla se genera de nuevo en cada transformación. Para 26 o 27 letras su coste es pequeño y el diseño permanece sencillo. Si el mismo objeto procesara millones de mensajes, podríamos guardar tablas de cifrado y descifrado durante su construcción y medir si la mejora resulta relevante.

## 7. Unicode, tildes y reversibilidad

Python str trabaja con texto Unicode. Una letra visible puede contener uno o varios puntos de código. Por ejemplo, ñ puede aparecer como un carácter precompuesto o como n seguida de una tilde combinante. Las formas de normalización permiten convertir entre determinadas representaciones equivalentes [P3].

El proyecto no normaliza el mensaje automáticamente. Esta decisión conserva la cadena que recibe el núcleo y evita introducir transformaciones ajenas a la sustitución.

En el alfabeto español, una ñ precompuesta participa en la rotación. En la secuencia `n\u0303`, el programa transforma la n y deja intacta la marca combinante. Si se aplica el descifrado con la misma configuración, se recupera exactamente esa misma secuencia de puntos de código.

También evitamos eliminar tildes mediante normalización y filtrado. Esa operación perdería información: una vez convertido á en a, el programa no podría averiguar qué vocal llevaba la tilde originalmente.

La garantía del núcleo es:

```python
cipher.decrypt(cipher.encrypt(text)) == text
```

Esta igualdad se refiere a la cadena Python recibida. Un navegador puede normalizar los finales de línea de un textarea durante el envío del formulario. No prometemos recuperar bytes de un archivo ni codificaciones que no forman parte de la entrada del algoritmo.

## 8. Qué alternativas existen para programar el algoritmo

| Alternativa | Ventaja | Aspecto que debes considerar |
| --- | --- | --- |
| ord y chr | Muestra explícitamente la aritmética de los códigos de caracteres | Debes limitarte a rangos comprobados; Ñ no ocupa la posición que exige el alfabeto español |
| Bucle con alphabet.index | Muy fácil de seguir carácter a carácter | Busca posiciones repetidamente y puede costar O(L·N) para texto de longitud L |
| Diccionario y join | Expresa sustituciones y conserva caracteres desconocidos mediante get | Requiere construir el mapa y recorrer el texto en Python |
| maketrans y translate | Expresa directamente una traducción de caracteres y funciona con alfabetos explícitos | La explicación debe distinguir tabla, caracteres y representación Unicode |
| codecs con rot_13 | Permite experimentar con el desplazamiento fijo ROT13 | No sustituye una clase configurable con alfabeto español y clave arbitraria |

Una implementación alternativa con diccionario podría escribirse así:

```python
def shift_with_dict(text: str, alphabet: str, shift: int) -> str:
    size = len(alphabet)
    mapping = {
        char: alphabet[(index + shift) % size]
        for index, char in enumerate(alphabet)
    }
    return "".join(mapping.get(char, char) for char in text)
```

Esta función de ejemplo trabaja con una sola secuencia. Para conservar ambas cajas deben construirse mapas separados para mayúsculas y minúsculas. Rotar una única cadena que concatene las dos cajas permitiría que una mayúscula terminase convertida en minúscula. La implementación principal evita este problema porque rota primero las mayúsculas y después deriva su correspondencia en minúsculas.

La función del ejemplo sirve para analizar una sustitución sobre una sola secuencia. En el proyecto completo la validación del alfabeto y de los tipos corresponde a nuestras clases.

Con ord y chr, un ejemplo acotado al rango A-Z sería:

```python
def shift_ascii_upper(char: str, shift: int) -> str:
    if "A" <= char <= "Z":
        return chr((ord(char) - ord("A") + shift) % 26 + ord("A"))
    return char
```

No debemos combinar sin más `char.isalpha()` con ese cálculo. isalpha reconoce muchas letras Unicode que no pertenecen al rango A-Z. La condición explícita del ejemplo mantiene el cálculo dentro del alfabeto para el que se ha diseñado.

En la versión principal, crear las cadenas y la tabla cuesta O(N) y recorrer el mensaje cuesta O(L), con las consideraciones habituales del tamaño de los enteros usados como clave. Para N fijo y claves de la interfaz acotadas, el tiempo crece linealmente con la longitud del texto. La salida ocupa O(L) y la tabla O(N).

## 9. La factoría Flask y su configuración

`create_app()` construye una instancia Flask, aplica la configuración, registra el Blueprint y devuelve la aplicación. El patrón permite separar la creación del objeto de la ejecución del servidor [F1].

`Flask(__name__)` identifica el paquete para localizar, entre otros recursos, templates y static. Por eso las plantillas se encuentran dentro de cesar/templates y los estilos en cesar/static.

Los límites configurados son:

| Opción | Valor | Propósito |
| --- | ---: | --- |
| MAX_CONTENT_LENGTH | 256 KiB | Limitar el cuerpo completo de la petición |
| MAX_FORM_MEMORY_SIZE | 256 KiB | Acotar campos no archivados de formularios multipart |
| MAX_FORM_PARTS | 10 | Acotar el número de partes multipart |
| MAX_TEXT_LENGTH | 10.000 | Límite propio del texto que procesa la vista |

Los tres primeros pertenecen a Flask; MAX_TEXT_LENGTH es una opción de nuestra aplicación. Flask documenta los límites de recursos y el escape de HTML como medidas que deben configurarse de acuerdo con el contexto de cada aplicación [F3].

El límite del cuerpo se mide en bytes. `len(text)` se mide en puntos de código de la cadena Python. No son la misma magnitud: un emoji puede ocupar varios bytes, y el formulario también incorpora nombres de campos y codificación de transporte.

Si la petición excede el límite, Werkzeug genera RequestEntityTooLarge. El manejador registrado devuelve una explicación y el estado HTTP 413. Una entrada con formato incorrecto dentro del límite devuelve 400.

### Cabeceras y sesiones

La aplicación envía `Cache-Control: no-store`, una política CSP que bloquea scripts y contenido externo no previsto, `X-Content-Type-Options: nosniff` y `Referrer-Policy: no-referrer`. Las plantillas conservan el escape automático de Jinja y no usan el filtro safe para datos del usuario.

No utilizamos cookies de sesión, autenticación ni historial persistente. Por tanto, el proyecto no necesita SECRET_KEY. Si más adelante incorporas sesiones o formularios que cambien estado persistente, tendrás que añadir la configuración y la protección CSRF correspondientes a esas funciones.

## 10. El Blueprint y el recorrido de una petición

`bp = Blueprint("main", __name__)` agrupa la vista web. El decorador `@bp.route("/", methods=["GET", "POST"])` registra una misma dirección para mostrar el formulario y procesarlo.

1. Con GET, la vista prepara los valores iniciales y devuelve index.html.
2. Con POST, lee cada campo mediante request.form.get.
3. validate_form comprueba el texto, el alfabeto, la operación y la clave.
4. La validación construye un CaesarCipher con datos ya aceptados.
5. La vista llama a encrypt o decrypt.
6. render_template entrega el resultado y la configuración a Jinja.
7. Flask devuelve el HTML y las cabeceras de respuesta.

La excepción FormValidationError hereda de ValueError para identificar errores corregibles del formulario. La vista captura únicamente esa excepción. Un fallo inesperado de programación no se disfraza de error del usuario.

`current_app` permite consultar la configuración de la aplicación activa sin importar una instancia global. Así, cada aplicación creada por la factoría mantiene sus propios límites.

### Validación de la clave

```python
raw_shift = values["shift"].strip()
if re.fullmatch(r"[+-]?[0-9]{1,7}", raw_shift) is None:
    raise FormValidationError("El desplazamiento debe ser un número entero.")
shift = int(raw_shift)
```

La expresión admite un signo opcional y entre una y siete cifras ASCII. fullmatch exige que coincida toda la cadena. Después int convierte el contenido en un entero y una segunda comprobación aplica los límites -1.000.000 y 1.000.000.

Esta secuencia evita aceptar decimales, notación exponencial y guiones bajos, y evita enviar cadenas numéricas gigantes a int. En cambio, en el dominio no se impone ese límite: allí trabajamos directamente con un entero Python.

### Validación del texto

Utilizamos `text.strip()` únicamente para detectar un mensaje vacío o compuesto solo por espacios en blanco. No reasignamos su resultado a text. Por eso los espacios del principio y del final permanecen en el mensaje transformado.

El atributo required y los límites HTML ayudan al usuario, pero el servidor vuelve a validar todos los datos porque una petición HTTP puede enviarse sin usar el formulario.

## 11. Las plantillas y los estilos

base.html define el documento, el idioma, la hoja de estilos y los bloques de contenido. index.html hereda esa estructura mediante extends y añade el formulario. error.html aprovecha la misma base para explicar el error 413.

`url_for('main.index')` construye la dirección de la vista registrada en el Blueprint. `url_for('static', filename='style.css')` obtiene la dirección del CSS. Evitamos escribir rutas absolutas del equipo o enlaces dependientes de una carpeta concreta.

Cada campo tiene una etiqueta asociada. El error utiliza role="alert". Los controles conservan un contorno visible al recibir el foco. La correspondencia entre alfabetos utiliza una tabla con encabezados y un contenedor con desplazamiento horizontal.

CSS Grid crea dos columnas en pantallas amplias. Una media query cambia la distribución a una columna a partir de 800 píxeles. El tamaño de letra del título usa clamp para adaptarse a la anchura disponible.

No se necesita JavaScript para realizar una operación de formulario que ya resuelve Flask. Esto reduce dependencias y mantiene visible el recorrido de la petición.

Hay un salto de línea deliberado inmediatamente después de abrir cada textarea. El analizador HTML omite ese primer salto de línea; el siguiente pertenece ya al contenido. Así, si el mensaje comienza con un salto de línea, la plantilla evita que desaparezca al volver a mostrarlo.

## 12. Prepararlo y abrirlo en PyCharm

### 12.1. Abrir la carpeta correcta

Descomprime el proyecto. En PyCharm selecciona File → Open y elige la carpeta cesar_flask que contiene run.py y requirements.txt. No abras únicamente el archivo domain.py ni selecciones su subcarpeta como proyecto.

Puedes abrirlo como proyecto Python. El asistente específico de Flask es una comodidad adicional cuando está disponible en tu instalación; el punto de entrada run.py evita depender de él.

### 12.2. Configurar el intérprete

Crea un entorno virtual del proyecto con Python 3.12, en la carpeta .venv. Deja desactivada la herencia de paquetes globales. Si ya existe, selecciona su ejecutable:

| Sistema | Ejecutable |
| --- | --- |
| Ubuntu / Linux / macOS | .venv/bin/python |
| Windows | .venv\Scripts\python.exe |

La documentación de JetBrains describe tanto la creación de un Virtualenv como la selección de uno existente [J1]. Los nombres concretos de los menús pueden variar entre versiones: utiliza el selector de intérprete o Settings → Python Interpreter / Project Structure, según aparezca en tu instalación.

Si prefieres crearlo desde la terminal en Ubuntu:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
```

En Windows puedes evitar la activación del entorno:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
```

venv crea un entorno aislado para las dependencias del proyecto. El entorno se vuelve a crear en cada equipo y no debe copiarse como si fuera el código fuente [P5]. Usamos `python -m pip` para invocar pip desde el mismo intérprete que utilizará la aplicación.

### 12.3. Elegir las dependencias

requirements.txt fija Flask 3.1.3 como dependencia directa. requirements-lock.txt contiene también las versiones exactas de sus dependencias transitivas utilizadas durante la comprobación. Esta última opción permite reproducir de forma más precisa el entorno de ejecución.

requirements-dev.txt incorpora además pytest y Ruff. Son herramientas de desarrollo, no requisitos para atender una petición web.

El registro oficial de cambios de Flask documenta la versión 3.1.3 [F5]. No presentamos las versiones fijadas como una promesa de que serán las más recientes en cualquier fecha futura. Si actualizas las dependencias, vuelve a ejecutar las pruebas.

### 12.4. Ejecutar

Abre run.py y selecciona Run. También se entrega una configuración compartida en .run/Cesar_Flask.run.xml. Si tu versión no la muestra, crea una configuración Python desde Run → Edit Configurations:

| Campo | Valor |
| --- | --- |
| Nombre | Cesar Flask |
| Script path | run.py dentro de la raíz del proyecto |
| Working directory | Carpeta cesar_flask |
| Python interpreter | Entorno .venv del proyecto |
| Parameters | Vacío |

JetBrains permite especificar el script, el intérprete y el directorio de trabajo en las configuraciones de ejecución Python [J2].

El programa muestra la dirección http://127.0.0.1:5000/. Ábrela en el mismo ordenador donde ejecutas el servidor.

run.py contiene el guardián `if __name__ == "__main__":`. Este bloque inicia el servidor cuando ejecutas el archivo directamente. Importar app desde otro módulo no arranca automáticamente otro servidor.

### 12.5. Depurar

Coloca un breakpoint en `_transform`. Ejecuta Debug sobre run.py y envía un formulario. Inspecciona self.shift, self.effective_shift, source, target y table.

Puedes avanzar una línea cada vez para ver cuándo aparece la tabla de traducción y cómo se genera la cadena resultante. El punto de entrada usa debug=False y no activa el recargador; esto facilita depurar un único proceso en PyCharm.

Si prefieres recarga automática fuera de esa sesión de depuración, utiliza:

```bash
python -m flask --app cesar:create_app run --debug
```

La CLI de Flask reconoce las factorías denominadas create_app [F1]. Reserva ese modo para desarrollo local.

## 13. Pruebas y comprobaciones

Desde la raíz del proyecto y con su entorno seleccionado:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
python -m ruff check .
```

Flask ofrece un cliente de pruebas que envía peticiones a la aplicación sin iniciar un servidor real. La documentación oficial muestra su integración con fixtures de pytest [F2].

La suite incluye 44 casos de prueba, algunos de ellos parametrizados. Dentro de varios casos se recorren múltiples claves o muestras Unicode, de modo que la cantidad de comprobaciones lógicas supera la cantidad de casos que muestra pytest.

| Área | Comportamiento comprobado |
| --- | --- |
| Vectores conocidos | Ejemplos latino y español con resultados explícitos |
| Reversibilidad | Todas las claves efectivas en ambos alfabetos |
| Unicode | Acentos, marcas combinantes, emojis y muestras deterministas |
| Tipos | Rechazo de claves booleanas y datos incompatibles |
| Alfabetos | Rechazo de duplicados y conversiones de caja ambiguas |
| Formulario | Campos ausentes, valores desconocidos, claves inválidas y límites |
| HTTP | Respuestas 200, 400 y 413 |
| Presentación | HTML del usuario escapado y espacios conservados |
| Aislamiento | Configuraciones de dos factorías independientes |

Las muestras se generan con una semilla fija para que los fallos puedan reproducirse. La prueba de ida y vuelta es necesaria, pero no suficiente por sí sola: dos funciones podrían equivocarse de forma compensatoria. Los vectores de salida conocida verifican además el resultado exacto esperado.

La verificación realizada terminó con 44 pruebas superadas y sin incidencias en Ruff. No se completó la revisión visual en un navegador: el navegador del entorno de preparación no estaba disponible y el navegador remoto no pudo acceder al servidor local. Las pruebas HTTP sí ejercitan las rutas y el HTML generado. Tampoco se ejecutó el IDE PyCharm en este entorno.

Estas pruebas no certifican seguridad criptográfica. Confirman el comportamiento que hemos definido para el programa.

## 14. Problemas habituales al ejecutar

| Síntoma | Causa probable y solución |
| --- | --- |
| ModuleNotFoundError: flask | Se ejecuta otro intérprete o faltan dependencias. Instala con el Python de .venv y comprueba el intérprete de PyCharm |
| ModuleNotFoundError: cesar | Ejecuta run.py desde la raíz, conserva la carpeta cesar y su __init__.py; no ejecutes web.py como script independiente |
| TemplateNotFound | Revisa que templates esté dentro del paquete cesar y que no se haya cambiado el nombre de index.html |
| Address already in use | Otro proceso utiliza el puerto 5000. Detén la instancia anterior o cambia el puerto de run.py |
| No aparece el resultado | El formulario puede contener un valor fuera de los límites; revisa el mensaje de validación |
| El descifrado no coincide | Usa la misma clave y el mismo alfabeto con los que se cifró; no cambies el signo manualmente |
| Cambia el resultado de Hola, mundo! | La versión española contiene Ñ y por tanto utiliza posiciones diferentes |
| Error al crear venv en Ubuntu | Instala el paquete venv correspondiente a tu versión de Python |

## 15. Qué cambiaría para ampliar el proyecto

Para un segundo cifrado con características similares podríamos introducir una interfaz común con encrypt y decrypt, mediante una clase abstracta o un Protocol. La decisión se justifica cuando exista una necesidad real de intercambiar implementaciones.

Para una API JSON, añadiríamos un Blueprint independiente y reutilizaríamos CaesarCipher. Las reglas del algoritmo seguirían en el dominio, mientras el adaptador JSON tendría su propia validación de tipos y estructura.

Para un uso intensivo con muchas transformaciones del mismo objeto, podríamos precalcular las tablas de traducción. Antes de introducir cachés, mediríamos el coste real y comprobaríamos si compensa la complejidad adicional.

Si añadimos cuentas o historial, serán necesarios un diseño de almacenamiento, autenticación y controles asociados a las nuevas acciones. En su estado actual el proyecto transforma mensajes sin guardarlos.

## 16. Ejecución local y eventual despliegue

El servidor de run.py escucha en 127.0.0.1:5000. Es adecuado para desarrollar y realizar ejercicios en el propio equipo.

La documentación oficial de Flask indica que su servidor de desarrollo no debe utilizarse para un despliegue de producción. Para publicar una aplicación se utiliza un servidor WSGI y la configuración de alojamiento correspondiente [F4]. Un eventual despliegue requeriría además revisar HTTPS y los límites y tiempos del servidor.

El servidor recibe el texto del formulario para transformarlo. La ausencia de historial en el programa y no-store no equivalen a que el mensaje nunca haya existido en memoria ni a que el navegador no pueda conservar información de formularios.

## 17. Funciones, estructuras y comandos de referencia

| Elemento | Para qué se utiliza aquí |
| --- | --- |
| class | Definir los tipos Alphabet y CaesarCipher |
| dataclass | Generar constructor y métodos habituales de objetos de datos |
| __post_init__ | Comprobar invariantes al terminar la construcción |
| @property | Consultar size y effective_shift sin mantener datos duplicados |
| str / int | Representar texto Unicode y desplazamientos enteros |
| type / isinstance | Comprobar tipos según el contrato elegido |
| len / set | Medir el alfabeto y detectar caracteres repetidos |
| any | Detectar conversiones de caja incompatibles |
| lower / isalpha / isupper | Construir y comprobar correspondencias de caja |
| % | Reducir la clave a un desplazamiento circular |
| [inicio:] / [:fin] | Construir la rotación del alfabeto |
| str.maketrans | Generar el mapa de sustitución |
| str.translate | Aplicar el mapa sobre todo el mensaje |
| strip | Detectar texto vacío y limpiar espacios de la clave, sin recortar el mensaje |
| re.fullmatch | Comprobar la sintaxis completa del entero de formulario |
| raise / try / except | Comunicar errores concretos y mostrar correcciones al usuario |
| Blueprint | Agrupar la vista web |
| request.form.get | Leer campos del formulario de manera acotada |
| current_app | Acceder a la configuración de la aplicación activa |
| render_template / url_for | Generar HTML y direcciones mediante Flask y Jinja |
| errorhandler / after_request | Gestionar el error 413 y añadir cabeceras |
| python -m venv | Crear el entorno virtual |
| python -m pip | Instalar dependencias con el intérprete elegido |
| python run.py | Arrancar el punto de entrada del proyecto |
| python -m pytest | Ejecutar la suite de pruebas |
| python -m ruff check . | Revisar errores y estilo según la configuración |

## 18. Fuentes oficiales consultadas

Las referencias documentan las APIs y los patrones utilizados. El diseño específico del proyecto, los ejemplos, las decisiones de alfabeto y la explicación matemática son elaboración propia.

- [[P1] Python 3.12, dataclasses](https://docs.python.org/3.12/library/dataclasses.html)
- [[P2] Python 3.12, tipos de cadena, maketrans y translate](https://docs.python.org/3.12/library/stdtypes.html#str.maketrans)
- [[P3] Python 3.12, unicodedata y normalización](https://docs.python.org/3.12/library/unicodedata.html)
- [[P4] Python 3.12, clases y convenciones de atributos](https://docs.python.org/3.12/tutorial/classes.html)
- [[P5] Python 3.12, entornos virtuales](https://docs.python.org/3.12/library/venv.html)
- [[F1] Flask, factorías de aplicación](https://flask.palletsprojects.com/en/stable/patterns/appfactories/)
- [[F2] Flask, pruebas de aplicaciones](https://flask.palletsprojects.com/en/stable/testing/)
- [[F3] Flask, consideraciones de seguridad web](https://flask.palletsprojects.com/en/stable/web-security/)
- [[F4] Flask, despliegue](https://flask.palletsprojects.com/en/stable/deploying/)
- [[F5] Flask, registro de cambios](https://flask.palletsprojects.com/en/stable/changes/)
- [[J1] JetBrains, entornos virtuales en PyCharm](https://www.jetbrains.com/help/pycharm/creating-virtual-environment.html)
- [[J2] JetBrains, configuración de ejecución Python](https://www.jetbrains.com/help/pycharm/run-debug-configuration-python.html)

Consulta realizada el 26 de noviembre de 2026. Las páginas estables pueden mostrar revisiones posteriores a las versiones comprobadas del proyecto.

## 19. Código fuente completo

La edición HTML de esta guía incorpora a continuación el contenido íntegro de todos los archivos ejecutables, plantillas, estilos, pruebas y configuraciones. El mismo listado se entrega en FUENTE_COMPLETA.txt y los archivos originales están organizados en el ZIP.
