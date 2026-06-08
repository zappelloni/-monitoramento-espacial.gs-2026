"""
╔══════════════════════════════════════════════════════════════╗
║       SISTEMA DE MONITORAMENTO DE MISSÃO ESPACIAL           ║
║       Global Solution 2026 — FIAP                           ║
║       Ciência da Computação — Turmas 1CCPK                   ║
╚══════════════════════════════════════════════════════════════╝

Integrantes:
  Felipe Pereira Restivo      - RM: 570712
  Gabriel Rodrigues Zappelloni - RM: 572060
  Maykon de Lima Silva         - RM: 574022
"""

import random
import time
import os
from datetime import datetime

# ─────────────────────────────────────────────
#  CONSTANTES E LIMITES OPERACIONAIS
# ─────────────────────────────────────────────

LIMITES = {
    "temperatura_min": -30.0,   # °C
    "temperatura_max": 80.0,    # °C
    "energia_min": 15.0,        # % da bateria
    "energia_max": 100.0,
    "painel_min": 0.0,          # W (painel solar)
    "painel_critico": 50.0,     # W — abaixo disso é alerta
    "sinal_min": 0,             # dBm
    "sinal_critico": -90,       # dBm — sinal fraco
}

MODULOS = ["Alpha", "Beta", "Gamma", "Delta"]

HISTORICO = []  # armazena snapshots de leituras

# ─────────────────────────────────────────────
#  UTILITÁRIOS DE DISPLAY
# ─────────────────────────────────────────────

def limpar_tela():
    os.system("cls" if os.name == "nt" else "clear")


def linha(char="═", n=62):
    return char * n


def cabecalho():
    print(linha())
    print("  🚀  SISTEMA DE MONITORAMENTO — MISSÃO ESPACIAL EXPERIMENTAL")
    print(f"       {datetime.now().strftime('%d/%m/%Y  %H:%M:%S')}")
    print(linha())


def cor(texto, nivel):
    """Retorna texto com cor ANSI conforme nível de alerta."""
    CORES = {
        "ok":       "\033[92m",  # verde
        "aviso":    "\033[93m",  # amarelo
        "critico":  "\033[91m",  # vermelho
        "reset":    "\033[0m",
        "azul":     "\033[94m",
        "negrito":  "\033[1m",
    }
    return f"{CORES.get(nivel, '')}{texto}{CORES['reset']}"


def barra_progresso(valor, maximo, largura=20):
    """Gera barra visual de progresso."""
    proporcao = min(max(valor / maximo, 0), 1)
    preenchido = int(proporcao * largura)
    vazio = largura - preenchido
    return f"[{'█' * preenchido}{'░' * vazio}] {valor:.1f}%"

# ─────────────────────────────────────────────
#  GERAÇÃO DE DADOS SIMULADOS
# ─────────────────────────────────────────────

def simular_leitura(modo_critico=False):
    """Gera dados simulados dos sensores da missão."""
    if modo_critico:
        temperatura = random.uniform(85, 120)
        energia = random.uniform(5, 14)
        painel_solar = random.uniform(0, 45)
        sinal_dbm = random.randint(-110, -95)
        status_modulos = {m: random.choice(["OPERACIONAL", "FALHA", "FALHA"])
                          for m in MODULOS}
    else:
        temperatura = random.uniform(-20, 90)
        energia = random.uniform(10, 100)
        painel_solar = random.uniform(20, 250)
        sinal_dbm = random.randint(-100, -40)
        status_modulos = {m: random.choice(["OPERACIONAL", "OPERACIONAL", "STANDBY", "FALHA"])
                          for m in MODULOS}

    consumo_watts = random.uniform(80, 200)
    horas_autonomia = (energia / 100 * 500) / consumo_watts if consumo_watts > 0 else 0

    leitura = {
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "temperatura": round(temperatura, 2),
        "energia_bateria": round(energia, 1),
        "painel_solar_w": round(painel_solar, 1),
        "consumo_w": round(consumo_watts, 1),
        "autonomia_h": round(horas_autonomia, 2),
        "sinal_dbm": sinal_dbm,
        "modulos": status_modulos,
    }
    HISTORICO.append(leitura)
    if len(HISTORICO) > 50:
        HISTORICO.pop(0)
    return leitura


# ─────────────────────────────────────────────
#  ANÁLISE E GERAÇÃO DE ALERTAS
# ─────────────────────────────────────────────

def analisar_alertas(leitura):
    """Verifica condições críticas e retorna lista de alertas."""
    alertas = []

    # Temperatura
    if leitura["temperatura"] > LIMITES["temperatura_max"]:
        alertas.append(("critico", f"⚠  TEMPERATURA CRÍTICA: {leitura['temperatura']}°C (máx: {LIMITES['temperatura_max']}°C)"))
    elif leitura["temperatura"] < LIMITES["temperatura_min"]:
        alertas.append(("critico", f"⚠  TEMPERATURA BAIXA: {leitura['temperatura']}°C (mín: {LIMITES['temperatura_min']}°C)"))

    # Energia
    if leitura["energia_bateria"] < LIMITES["energia_min"]:
        alertas.append(("critico", f"⚠  BATERIA CRÍTICA: {leitura['energia_bateria']}% — RISCO DE DESLIGAMENTO"))
    elif leitura["energia_bateria"] < 30:
        alertas.append(("aviso", f"⚡  Bateria baixa: {leitura['energia_bateria']}%"))

    # Painel solar
    if leitura["painel_solar_w"] < LIMITES["painel_critico"]:
        alertas.append(("aviso", f"☀  Geração solar reduzida: {leitura['painel_solar_w']} W"))

    # Sinal de comunicação
    if leitura["sinal_dbm"] < LIMITES["sinal_critico"]:
        alertas.append(("critico", f"📡  SINAL PERDIDO: {leitura['sinal_dbm']} dBm"))
    elif leitura["sinal_dbm"] < -80:
        alertas.append(("aviso", f"📡  Sinal fraco: {leitura['sinal_dbm']} dBm"))

    # Módulos
    for modulo, status in leitura["modulos"].items():
        if status == "FALHA":
            alertas.append(("critico", f"🔴  MÓDULO {modulo} EM FALHA"))

    return alertas


def tomada_de_decisao(alertas, leitura):
    """Respostas automatizadas baseadas nas condições detectadas."""
    acoes = []

    niveis_criticos = [a for a in alertas if a[0] == "critico"]

    if leitura["energia_bateria"] < LIMITES["energia_min"]:
        acoes.append("→ AÇÃO: Ativando modo de economia de energia (desligando sistemas não essenciais)")
    if leitura["temperatura"] > LIMITES["temperatura_max"]:
        acoes.append("→ AÇÃO: Iniciando protocolo de resfriamento térmico")
    if leitura["sinal_dbm"] < LIMITES["sinal_critico"]:
        acoes.append("→ AÇÃO: Redirecionando antena para última posição com sinal estável")
    if any("FALHA" in a[1] for a in alertas):
        acoes.append("→ AÇÃO: Ativando sistemas redundantes dos módulos em falha")
    if leitura["painel_solar_w"] < LIMITES["painel_critico"] and leitura["energia_bateria"] < 40:
        acoes.append("→ AÇÃO: Priorizando carga da bateria — reduzindo consumo em 30%")
    if len(niveis_criticos) >= 3:
        acoes.append("→ AÇÃO EMERGENCIAL: Iniciando protocolo de contingência total da missão")

    return acoes


# ─────────────────────────────────────────────
#  EXIBIÇÃO DO PAINEL DE MONITORAMENTO
# ─────────────────────────────────────────────

def exibir_painel(leitura, alertas, acoes):
    limpar_tela()
    cabecalho()

    # ── Seção 1: Energia ──────────────────────────────────────
    print(f"\n  {cor('SISTEMA ENERGÉTICO', 'negrito')}")
    print(linha("─", 62))

    nivel_bat = leitura["energia_bateria"]
    nivel_cor = "ok" if nivel_bat >= 30 else ("aviso" if nivel_bat >= 15 else "critico")
    print(f"  🔋 Bateria      {cor(barra_progresso(nivel_bat, 100), nivel_cor)}")

    print(f"  ☀  Painel Solar  {leitura['painel_solar_w']} W gerados")
    print(f"  ⚡ Consumo       {leitura['consumo_w']} W")
    print(f"  ⏱  Autonomia     {leitura['autonomia_h']} h restantes")

    # ── Seção 2: Ambiental ────────────────────────────────────
    print(f"\n  {cor('CONDIÇÕES AMBIENTAIS', 'negrito')}")
    print(linha("─", 62))

    temp = leitura["temperatura"]
    temp_cor = "ok" if LIMITES["temperatura_min"] <= temp <= LIMITES["temperatura_max"] else "critico"
    print(f"  🌡  Temperatura  {cor(f'{temp}°C', temp_cor)}")

    sinal = leitura["sinal_dbm"]
    sinal_cor = "ok" if sinal >= -80 else ("aviso" if sinal >= -90 else "critico")
    print(f"  📡 Sinal Comun. {cor(f'{sinal} dBm', sinal_cor)}")

    # ── Seção 3: Módulos ──────────────────────────────────────
    print(f"\n  {cor('STATUS DOS MÓDULOS', 'negrito')}")
    print(linha("─", 62))

    for modulo, status in leitura["modulos"].items():
        icone = "🟢" if status == "OPERACIONAL" else ("🟡" if status == "STANDBY" else "🔴")
        s_cor = "ok" if status == "OPERACIONAL" else ("aviso" if status == "STANDBY" else "critico")
        print(f"  {icone} Módulo {modulo:<8} {cor(status, s_cor)}")

    # ── Seção 4: Alertas ─────────────────────────────────────
    print(f"\n  {cor('ALERTAS DO SISTEMA', 'negrito')}")
    print(linha("─", 62))

    if alertas:
        for nivel, msg in alertas:
            print(f"  {cor(msg, nivel)}")
    else:
        print(f"  {cor('✔  Todos os sistemas operando normalmente.', 'ok')}")

    # ── Seção 5: Ações Automatizadas ─────────────────────────
    if acoes:
        print(f"\n  {cor('TOMADA DE DECISÃO AUTOMATIZADA', 'negrito')}")
        print(linha("─", 62))
        for acao in acoes:
            print(f"  {cor(acao, 'azul')}")

    print(f"\n{linha()}")
    print("  [1] Nova leitura  [2] Simular crise  [3] Histórico  [0] Sair")
    print(linha())


def exibir_historico():
    limpar_tela()
    cabecalho()
    print(f"\n  {cor('HISTÓRICO DE LEITURAS', 'negrito')}")
    print(linha("─", 62))

    if not HISTORICO:
        print("  Nenhuma leitura registrada ainda.")
    else:
        print(f"  {'Hora':<10} {'Temp(°C)':<12} {'Bateria':<10} {'Painel(W)':<12} {'Sinal'}")
        print(linha("─", 62))
        for h in HISTORICO[-10:]:
            temp_cor = "ok" if LIMITES["temperatura_min"] <= h["temperatura"] <= LIMITES["temperatura_max"] else "critico"
            bat_cor  = "ok" if h["energia_bateria"] >= 30 else "critico"
            print(
                f"  {h['timestamp']:<10} "
                f"{cor(str(h['temperatura'])+'°C', temp_cor):<22} "
                f"{cor(str(h['energia_bateria'])+'%', bat_cor):<20} "
                f"{h['painel_solar_w']:<12} "
                f"{h['sinal_dbm']} dBm"
            )

    print(f"\n{linha()}")
    input("  Pressione ENTER para voltar...")


# ─────────────────────────────────────────────
#  LOOP PRINCIPAL
# ─────────────────────────────────────────────

def main():
    print(cor("""
╔══════════════════════════════════════════════════════════════╗
║    🚀  MISSÃO ESPACIAL — SISTEMA DE MONITORAMENTO           ║
║        Global Solution 2026 — FIAP  1CC                     ║
╚══════════════════════════════════════════════════════════════╝
    """, "azul"))
    print("  Inicializando sensores", end="")
    for _ in range(5):
        time.sleep(0.3)
        print(".", end="", flush=True)
    print(cor("  OK\n", "ok"))
    time.sleep(0.5)

    # Primeira leitura automática
    leitura = simular_leitura()
    alertas = analisar_alertas(leitura)
    acoes   = tomada_de_decisao(alertas, leitura)
    exibir_painel(leitura, alertas, acoes)

    while True:
        try:
            opcao = input("\n  Opção: ").strip()
        except KeyboardInterrupt:
            print(cor("\n\n  Sistema encerrado pelo operador.\n", "aviso"))
            break

        if opcao == "0":
            print(cor("\n  Encerrando monitoramento. Missão segura. 🚀\n", "ok"))
            break
        elif opcao == "1":
            leitura = simular_leitura(modo_critico=False)
            alertas = analisar_alertas(leitura)
            acoes   = tomada_de_decisao(alertas, leitura)
            exibir_painel(leitura, alertas, acoes)
        elif opcao == "2":
            print(cor("  ⚠  Simulando condição de crise...", "critico"))
            time.sleep(1)
            leitura = simular_leitura(modo_critico=True)
            alertas = analisar_alertas(leitura)
            acoes   = tomada_de_decisao(alertas, leitura)
            exibir_painel(leitura, alertas, acoes)
        elif opcao == "3":
            exibir_historico()
            exibir_painel(leitura, alertas, acoes)
        else:
            print(cor("  Opção inválida. Tente novamente.", "aviso"))


if __name__ == "__main__":
    main()
