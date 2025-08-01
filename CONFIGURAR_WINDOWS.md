# ================================
# CONFIGURAÇÕES DO WINDOWS PARA EXECUÇÃO CONTÍNUA
# Arquivo: CONFIGURAR_WINDOWS.md
# ================================

# 🔧 CONFIGURAÇÕES NECESSÁRIAS PARA EXECUÇÃO EM BACKGROUND

## 1. **Configurações de Energia**

### Painel de Controle → Opções de Energia:
- ✅ **Nunca desligar o HD**: Nunca
- ✅ **Suspender**: Nunca (ou pelo menos 4+ horas)
- ✅ **Hibernar**: Desabilitado
- ✅ **Desligar monitor**: Pode ficar (não afeta execução)

### Configurações Avançadas:
```
Configurações de Energia → Alterar configurações do plano → Alterar configurações avançadas
├── USB settings → USB selective suspend → Desabilitado
├── Sleep → Allow wake timers → Habilitado  
├── Sleep → Hybrid sleep → Desabilitado
└── Processor power management → Minimum processor state → 100%
```

## 2. **Configurações de Rede**

### Adapter de Rede:
- ✅ **Permitir que o computador desligue este dispositivo**: DESMARCAR
- ✅ **Permitir que este dispositivo desperte o computador**: MARCAR

## 3. **Agendador de Tarefas Windows**

### Para execução automática:
```powershell
# Criar tarefa no Agendador
schtasks /create /tn "RoboWF74_Noturno" /tr "C:\caminho\para\executar_background.py" /sc daily /st 02:00 /ru SYSTEM
```

## 4. **Variáveis de Ambiente**

### Para modo headless funcionar:
```
DISPLAY=:0.0
PLAYWRIGHT_BROWSERS_PATH=C:\ms-playwright
```

## 5. **Firewall e Antivírus**

### Exceções necessárias:
- ✅ **Python.exe**: Permitir conexões
- ✅ **msedgedriver.exe**: Permitir conexões  
- ✅ **Diretório do projeto**: Excluir do antivírus

## 6. **Configurações de RDP (Acesso Remoto)**

### Se usar área de trabalho remota:
```
Registry Editor (regedit):
HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Terminal Server
├── fDenyTSConnections = 0
└── PortNumber = 3389

Services:
├── Remote Desktop Services → Automatic
└── Remote Desktop Configuration → Automatic
```

## 7. **Logs e Monitoramento**

### Arquivos para acompanhar:
- `log/robo_background_*.log` → Execução principal
- `log/robo_wf74_*.log` → Logs detalhados
- `cir_wf.xlsx` → Progresso no Excel

### Comandos para monitorar:
```powershell
# Ver logs em tempo real
Get-Content -Path "log\robo_background_*.log" -Wait -Tail 50

# Verificar processos
Get-Process python | Where-Object {$_.ProcessName -eq "python"}

# Status da rede
Test-NetConnection google.com -Port 80
```

## 8. **Teste de Funcionalidade**

### Script de teste:
```python
# teste_background.py
import time
import logging

logging.basicConfig(level=logging.INFO)

print("🧪 TESTE DE EXECUÇÃO EM BACKGROUND")
print("Bloqueie a tela (Win+L) agora...")

for i in range(10):
    time.sleep(10)
    logging.info(f"⏰ Ainda executando... {i+1}/10")
    print(f"✅ Ciclo {i+1}: OK")

print("🎉 TESTE CONCLUÍDO - Execução funcionou com tela bloqueada!")
```

## 9. **Troubleshooting**

### Problemas Comuns:

#### Execução para quando bloqueia tela:
- ❌ **Causa**: Configurações de energia
- ✅ **Solução**: Configurar "Nunca suspender"

#### Browser fecha automaticamente:
- ❌ **Causa**: Sistema mata processos "inúteis"
- ✅ **Solução**: Usar modo headless + prioridade alta

#### Rede desconecta:
- ❌ **Causa**: Economia de energia do adaptador
- ✅ **Solução**: Desabilitar economia de energia da rede

#### CAPTCHA falha em headless:
- ❌ **Causa**: IA precisa de interface gráfica
- ✅ **Solução**: Configurar resolução virtual ou VNC

## 10. **Monitoramento Remoto**

### Acesso via navegador (opcional):
```python
# monitoring_server.py - Servidor web simples para acompanhar
from flask import Flask, render_template
import json

app = Flask(__name__)

@app.route('/')
def monitor():
    # Lê status do robô
    return render_template('status.html', status=get_robot_status())

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

### Acesso via aplicativo móvel:
- **TeamViewer**: Acesso remoto completo
- **Chrome Remote Desktop**: Gratuito do Google
- **AnyDesk**: Alternativa leve
