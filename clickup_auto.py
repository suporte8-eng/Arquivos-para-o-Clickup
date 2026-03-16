import os
import time
import shutil
import requests
from concurrent.futures import ThreadPoolExecutor

# ==============================
# CONFIGURAÇÃO
# ==============================

CLICKUP_TOKEN = "pk_81961297_WY4B2B5JUBHFN5V73IGEPFAYGTSETKWH"

LIST_ID = "901321175040"
PARENT_TASK_ID = "86ag3k86p"

PASTA_ENTRADA = r"O:\Suporte Técnico\Mateus Schiavo\Soluções\Arquivos para o Clickup\clickup_upload\Arquivos"
PASTA_PROCESSADO = r"O:\Suporte Técnico\Mateus Schiavo\Soluções\Arquivos para o Clickup\clickup_upload\processado"

MAX_THREADS = 10

os.makedirs(PASTA_PROCESSADO, exist_ok=True)

# ==============================
# HEADERS
# ==============================

headers_json = {
    "Authorization": CLICKUP_TOKEN,
    "Content-Type": "application/json"
}

headers_file = {
    "Authorization": CLICKUP_TOKEN
}

# ==============================
# PEGAR SUBTAREFAS EXISTENTES
# ==============================

def pegar_subtarefas():

    url = f"https://api.clickup.com/api/v2/task/{PARENT_TASK_ID}"

    r = requests.get(url, headers=headers_json)

    existentes = set()

    if r.status_code == 200:

        data = r.json()

        if "subtasks" in data:

            for sub in data["subtasks"]:

                existentes.add(sub["name"])

    return existentes


# ==============================
# CRIAR SUBTAREFA
# ==============================

def criar_subtarefa(nome):

    url = f"https://api.clickup.com/api/v2/list/{LIST_ID}/task"

    payload = {
        "name": nome,
        "parent": PARENT_TASK_ID
    }

    r = requests.post(url, json=payload, headers=headers_json)

    if r.status_code in [200, 201]:

        return r.json()["id"]

    print("Erro criando:", r.text)

    return None


# ==============================
# ANEXAR ARQUIVO
# ==============================

def anexar_arquivo(task_id, caminho):

    url = f"https://api.clickup.com/api/v2/task/{task_id}/attachment"

    with open(caminho, "rb") as f:

        files = {
            "attachment": (os.path.basename(caminho), f)
        }

        r = requests.post(url, headers=headers_file, files=files)

    if r.status_code not in [200, 201]:

        print("Erro anexando:", r.text)


# ==============================
# PROCESSAR ARQUIVO
# ==============================

def processar_arquivo(caminho, existentes):

    nome = os.path.basename(caminho)

    if nome in existentes:

        print("Ignorado (já existe):", nome)
        return

    print("Criando:", nome)

    task_id = criar_subtarefa(nome)

    if task_id:

        anexar_arquivo(task_id, caminho)

        destino = os.path.join(PASTA_PROCESSADO, nome)

        shutil.move(caminho, destino)

        print("Finalizado:", nome)


# ==============================
# INÍCIO
# ==============================

print("Buscando subtarefas existentes...")

existentes = pegar_subtarefas()

print("Subtarefas já existentes:", len(existentes))

arquivos = []

for arquivo in os.listdir(PASTA_ENTRADA):

    caminho = os.path.join(PASTA_ENTRADA, arquivo)

    if os.path.isfile(caminho):

        arquivos.append(caminho)

print("Arquivos encontrados:", len(arquivos))

# ==============================
# PROCESSAMENTO PARALELO
# ==============================

with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:

    for caminho in arquivos:

        executor.submit(processar_arquivo, caminho, existentes)

print("Upload finalizado.")