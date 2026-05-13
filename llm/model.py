"""Qwen2.5 Inference Engine.

Phase 3.3: QwenLLM-Klasse mit:
- 4-bit Quantisierung (BitsAndBytesConfig) auf cuda, sonst float32 CPU
- apply_chat_template inkl. tools
- Agentic Loop (max 5 Tool-Call Iterationen)
- History pro Session, reset()
"""

import json

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

from config import settings
from llm.prompt import SYSTEM_PROMPT
from llm.tool_parser import clean_response, parse_tool_call

MAX_TOOL_ITERATIONS = 5
MAX_NEW_TOKENS = 512


class QwenLLM:
    def __init__(self, tool_map: dict, tools: list) -> None:
        self.tool_map = tool_map
        self.tools = tools

        if settings.device == "cuda":
            quant_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_quant_type="nf4",
            )
            torch_dtype = torch.float16
        else:
            quant_config = None
            torch_dtype = torch.float32

        print(f"[LLM] Lade Tokenizer fuer '{settings.qwen_model_path}'...")
        self.tokenizer = AutoTokenizer.from_pretrained(settings.qwen_model_path)

        print(f"[LLM] Lade Modell (device={settings.device}, 4bit={quant_config is not None})...")
        # transformers v5 hat sehr strikte Typings auf from_pretrained ueber einen
        # PreTrainedModel-bound _Wrapped. Wir uebergeben einen str-Pfad, was zur
        # Laufzeit ok ist - mypy braucht den ignore-Hint.
        self.model = AutoModelForCausalLM.from_pretrained(  # type: ignore
            settings.qwen_model_path,
            quantization_config=quant_config,
            torch_dtype=torch_dtype,
            device_map="auto" if settings.device == "cuda" else None,
        )
        if settings.device != "cuda":
            self.model = self.model.to("cpu")  # type: ignore[arg-type]

        print("[LLM] Qwen bereit.")
        self.reset()

    def reset(self) -> None:
        self.history: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]

    def run(self, user_message: str) -> str:
        if user_message:
            self.history.append({"role": "user", "content": user_message})

        for _ in range(MAX_TOOL_ITERATIONS):
            text = self.tokenizer.apply_chat_template(
                self.history,
                tools=self.tools or None,
                add_generation_prompt=True,
                tokenize=False,
            )
            inputs = self.tokenizer(text, return_tensors="pt").to(self.model.device)

            with torch.no_grad():
                output = self.model.generate(  # type: ignore[misc,operator]
                    **inputs,
                    max_new_tokens=MAX_NEW_TOKENS,
                    temperature=0.3,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                )

            decoded_raw = self.tokenizer.decode(
                output[0][inputs["input_ids"].shape[-1] :],
                skip_special_tokens=False,
            )
            decoded: str = decoded_raw if isinstance(decoded_raw, str) else "".join(decoded_raw)

            tool_call = parse_tool_call(decoded)
            if tool_call is None:
                response = clean_response(decoded)
                self.history.append({"role": "assistant", "content": response})
                return response

            print(f"[TOOL] {tool_call.name}({tool_call.arguments})")
            fn = self.tool_map.get(tool_call.name)
            if fn is None:
                result: dict = {"error": f"Tool '{tool_call.name}' nicht gefunden"}
            else:
                try:
                    result = fn(**tool_call.arguments)
                except Exception as e:
                    result = {"error": str(e)}

            self.history.append({"role": "assistant", "content": decoded})
            self.history.append(
                {
                    "role": "tool",
                    "name": tool_call.name,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )

        return "Ich konnte die Anfrage nicht abschliessen."
