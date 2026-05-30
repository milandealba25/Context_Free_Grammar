# Mini-Triton Grammar Parser

Entrega para la tarea **"Diseña una Gramatica (Mini-Triton) y Construye un Parser"**.

El proyecto implementa un lexer, un parser recursive descent LL y la construccion de AST para un subconjunto controlado de Mini-Triton. El programa recibe un archivo fuente, reporta `VALIDO` o `INVALIDO` y, cuando el archivo es valido, imprime el AST.

## Requisitos

- Python 3.10 o superior.
- No requiere dependencias externas para ejecutar el parser ni las pruebas.

## Clonar el repositorio

```bash
git clone https://github.com/milandealba25/Context_Free_Grammar.git
cd Context_Free_Grammar
```

Si ya tienes el repositorio localmente:

```bash
git pull
```

## Ejecutar el parser

Usa el script principal con cualquier archivo Mini-Triton:

```bash
python mini_triton_parser.py examples/vector_add.mt
```

Salida esperada para un programa valido:

```text
VALIDO
{
  "Program": {
    "Kernel": {
      "name": "vector_add",
      ...
    }
  }
}
```

Tambien puedes ejecutar un caso invalido de prueba:

```bash
python mini_triton_parser.py tests/cases/invalid/01_missing_decorator.mt
```

Salida esperada:

```text
INVALIDO
Esperaba AT pero llego DEF
En: linea 1, columna 1
```

## Ejecutar pruebas

```bash
python -m unittest discover -s tests -v
```

La suite incluye 24 programas Mini-Triton:

- 12 casos validos.
- 12 casos invalidos.
- Verificacion de precedencia.
- Verificacion de asociatividad izquierda.
- Verificacion del CLI.

El manifiesto con resultado esperado esta en:

```text
tests/cases/manifest.json
```

## Estructura del proyecto

```text
.
├── PLANEACION.txt
├── README.md
├── docs/
│   └── gramatica.ebnf
├── examples/
│   └── vector_add.mt
├── mini_triton/
│   ├── ast_nodes.py
│   ├── cli.py
│   ├── errors.py
│   ├── lexer.py
│   └── parser.py
├── mini_triton_parser.py
└── tests/
    ├── cases/
    │   ├── invalid/
    │   ├── valid/
    │   └── manifest.json
    └── test_parser.py
```

## Lenguaje soportado

El parser acepta exactamente un kernel con la forma:

```mini-triton
@triton.jit
def nombre(parametros): {
  sentencia;
}
```

Construcciones soportadas:

- Decorador obligatorio `@triton.jit`.
- Definicion `def Nombre(parametros): { ... }`.
- Bloques con llaves, no indentacion estilo Python.
- Sentencias terminadas con `;`.
- Asignaciones `id = expr;`.
- Sentencias de expresion `expr;`.
- Parametros separados por coma.
- Anotacion opcional exacta `id: tl.constexpr`.
- Numeros enteros y decimales sin signo.
- Variables, llamadas y nombres calificados por punto.
- Argumentos posicionales separados por coma.
- Operadores `+`, `-`, `*`, `/` con precedencia usual.

Fuera de alcance:

- `if`, `for`, `while`, `return`.
- Argumentos nombrados como `mask=...`.
- Tipos distintos de `tl.constexpr`.
- Multiples kernels por archivo.
- Indentacion estilo Python.
- Asignacion a nombres calificados como `tl.x = 1`.

## Gramatica

La gramatica formal en EBNF esta documentada en:

```text
docs/gramatica.ebnf
```

Resumen de precedencia:

1. Parentesis, variables, numeros y llamadas.
2. Multiplicacion y division.
3. Suma y resta.

La asociatividad de operadores binarios es de izquierda a derecha.

## Diseno del AST

Nodos principales:

- `Program`
- `Kernel`
- `Param`
- `Assign`
- `ExprStmt`
- `BinaryOp`
- `Call`
- `Name`
- `Number`

El AST se imprime como JSON legible para facilitar revision y pruebas.

## Entregables

- Planeacion: `PLANEACION.txt`
- Codigo fuente: `mini_triton/` y `mini_triton_parser.py`
- Gramatica: `docs/gramatica.ebnf`
- Casos de prueba: `tests/cases/`
- README: este archivo
- Informe PDF: `docs/Informe_Mini_Triton.pdf`
- Informe editable: `docs/Informe_Mini_Triton.docx`
