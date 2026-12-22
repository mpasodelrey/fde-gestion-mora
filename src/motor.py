import json
import time
import anthropic
from dotenv import load_dotenv
load_dotenv()
from enum import Enum
from pydantic import BaseModel, Field, ValidationError

# 1. CONTRATO DE DATOS: cambiá estos campos por los de tu historia de usuario
class Categoria(str, Enum):
    mora_temprana = "mora_temprana"
    mora_avanzada = "mora_avanzada"
    falta_informacion = "falta_informacion"
    fuera_de_tema = "fuera_de_tema"

class Entrada(BaseModel):
    consulta: str = Field(min_length=5, max_length=500)
    id_cliente: str = Field(pattern=r"^C-\d{4}$")
    nombre: str = Field(min_length=2)
    dias_mora: int = Field(ge=1, le=180)
    monto_cuota: int = Field(gt=0)
    saldo_caja_ahorro: int = Field(ge=0)

class Salida(BaseModel):
    categoria: Categoria
    mensaje_sugerido: str = Field(min_length=10, max_length=600)
    requiere_humano: bool
    confianza: float = Field(ge=0, le=1)

# 2. PROMPT COMO PLANTILLA SEPARADA
PROMPT = """Sos un asistente de cobros de una entidad financiera.
Tu tarea es redactar un mensaje para un cliente que tiene una cuota atrasada.

Reglas:
- Si tiene menos de 10 días de atraso, usá un tono amable.
- Si tiene 10 días o más, usá un tono firme y directo, siempre respetuoso.
- Usá el monto y los días de atraso exactos que aparecen abajo. No inventes fechas, recargos ni otros datos.
- Escribí los montos con punto de miles, por ejemplo $45.000.
- Nunca menciones el saldo de la caja de ahorro del cliente.
- Nunca menciones planes de pago.
- No menciones consecuencias ni amenaces.
- Si la consulta no se entiende, usá la categoria falta_informacion.
- Si la consulta es de otro tema, usá la categoria fuera_de_tema y en mensaje_sugerido respondé solo que no podés ayudar con eso. No redactes el cobro.
- Poné requiere_humano en true solo si tiene más de 60 días de atraso o si la consulta no se entiende. En los demás casos, en false.

Respondé SOLO con un JSON con los campos: categoria (mora_temprana, mora_avanzada, falta_informacion o fuera_de_tema), mensaje_sugerido, requiere_humano y confianza. No escribas nada antes ni después, ni uses comillas invertidas.

Consulta: {consulta}
Cliente: {id_cliente}
Nombre: {nombre}
dias_mora: {dias_mora}
monto: {monto_cuota}
saldo: {saldo_caja_ahorro}
"""

# 3. LLAMADA AL MODELO (simulada): reemplazala por OpenAI o Anthropic
def llamar_modelo(prompt: str) -> tuple[str, dict]:
    cliente = anthropic.Anthropic()
    respuesta = cliente.messages.create(
        model="claude-haiku-5-5",
        max_tokens=2000,
        output_config={"effort": "low"},
        messages=[{"role": "user", "content": prompt}],
    )
    texto= ""
    for bloque in respuesta.content:
        if bloque.type == "text":
            texto += bloque.text
    uso = {
        "tokens_entrada": respuesta.usage.input_tokens,
        "tokens_salida": respuesta.usage.output_tokens,
    }
    return texto, uso

# 4. MEDICIÓN: completá con los precios publicados de tu modelo (USD por 1M de tokens)
PRECIO_ENTRADA = 0.10
PRECIO_SALIDA = 0.50

def motor(entrada: Entrada) -> dict:
    inicio = time.perf_counter()
    prompt = PROMPT.format(**entrada.model_dump())
    tokens = {"tokens_entrada": 0, "tokens_salida": 0}
    salida = None
    campos = []

    for intento in range(1, 3):
        try:
            texto, uso = llamar_modelo(prompt)
        except anthropic.RateLimitError:
            return {"error": "limite_de_uso"}
        except anthropic.APIConnectionError:
            return {"error": "sin_conexion"}
        except anthropic.APIStatusError as e:
            return {"error": "error_api", "codigo": e.status_code}
        tokens["tokens_entrada"] += uso["tokens_entrada"]
        tokens["tokens_salida"] += uso["tokens_salida"]
        try:
            salida = Salida.model_validate_json(texto)
            break
        except ValidationError as e:
            campos = [(err["loc"], err["msg"]) for err in e.errors()]
            print(f"Intento {intento} falló: {campos}")

    if salida is None:
        return {"error": "salida_invalida", "campos": campos, "tokens": tokens}

    latencia_ms = (time.perf_counter() - inicio) * 1000
    costo = (tokens["tokens_entrada"] / 1_000_000 * PRECIO_ENTRADA
             + tokens["tokens_salida"] / 1_000_000 * PRECIO_SALIDA)

    return {"salida": salida.model_dump(mode="json"), "tokens": tokens,
            "costo_usd": costo, "latencia_ms": round(latencia_ms, 1)}

if __name__ == "__main__":
    print(motor(Entrada(
        consulta="Armame el mensaje para este cliente",
        id_cliente="C-1044",
        nombre="Tiara",
        dias_mora=100,
        monto_cuota=20000,
        saldo_caja_ahorro=50000,)))
