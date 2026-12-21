"""Shared helpers for the automatic updates."""
import json, os, re, time, unicodedata, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'src')
AUTO = os.path.join(SRC, '_auto')
UFS = {'to': ('TO', 'Tocantins', '17'), 'rr': ('RR', 'Roraima', '14'), 'al': ('AL', 'Alagoas', '27'), 'rs': ('RS', 'Rio Grande do Sul', '43'), 'ro': ('RO', 'Rondônia', '11'), 'pr': ('PR', 'Paraná', '41'), 'sc': ('SC', 'Santa Catarina', '42'), 'sp': ('SP', 'São Paulo', '35'), 'rj': ('RJ', 'Rio de Janeiro', '33'), 'mg': ('MG', 'Minas Gerais', '31'), 'es': ('ES', 'Espírito Santo', '32'), 'ms': ('MS', 'Mato Grosso do Sul', '50'), 'am': ('AM', 'Amazonas', '13')}
BRT = timezone(timedelta(hours=-3))

def agora():
    return datetime.now(BRT)

def iso(d=None):
    return (d or agora()).isoformat(timespec='seconds')

def ler(p, padrao=None):
    try:
        with open(p, encoding='utf-8') as f: return json.load(f)
    except FileNotFoundError:
        return padrao

def gravar(p, obj, indent=None):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(obj, f, ensure_ascii=False, indent=indent)

def get_json(url, tentativas=5, timeout=90):
    err = None
    for k in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={'Accept': 'application/json', 'User-Agent': 'atlas-medico-prctracker/1.0'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                b = r.read()
                return json.loads(b.decode('utf-8')) if b else None
        except urllib.error.HTTPError as e:
            if e.code in (204, 404): return None
            err = e
        except Exception as e:
            err = e
        time.sleep(3 + 3 * k)
    raise err

def norm(s):
    return unicodedata.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode().lower()

# Medical-service filter (same terms as the report method; laboratory excluded).
INCLUI = re.compile(r'pronto atendimento|pronto.?socorro|\bupas?\b|operacionalizacao|\bmedic(o|a|os|as|ina)\b|plantao|plantoes|plantonista|anestesi|cirurgi|consultas? (medicas? )?especializad|ultrassonograf|ultrasonograf|laudo|terapia intensiva|\buti\b|intensivista|pediatr|ortoped|obstetr|ginecolog|cardiolog|psiquiatr|radiolog')
EXCLUI = re.compile(r'medicament|material|insumo|equipamento|aparelho|mobiliari|genero|alimenta|combustive|veiculo|locacao|manutencao|odontol|laborat|fisioterap|psicolog|veterin|curso|congresso|capacitac|treinamento|oxigenio|gases|ortese|protese|opme|lavanderia|limpeza|vigilancia|software|sistema de|uniforme|enxoval|dieta|nutricao|medico-hospitalar|medico hospitalar|hospitalares|instrumental|reagente|vacina|seringa|luva|fralda|cadeira|maca|ambulancia|transporte|exames laboratoriais|hemodialise de|reforma|construcao|obra|castra|canin|felin|animal|grampeador|clipe|tesoura|foco clinico|mesa|\bpedido\b|aquisicao|compra de|faculdade de medicina|fac\. medicina|ocupacion|admissiona|profissiografico|\bppp\b|anti.?hb|sorolog|hemograma|glicemia|caixas? de som|acolhimento institucional|institucionaliza|vistoria|pericia veterin|glp\b|normas tecnicas|\banac\b|aeronaut|aviacao|engenharia|arquitetura|monitoramento|leiloeir|agricultura familiar|refeic|\btaxi|cuidador|fonoaudiolog|pedreiro|carpinteir|contratacao de plano de saude|planos? de saude (empresarial|coletivo)|planos? ou seguros|seguro de|caneta|avaliacao de valores|locatici|anatomia patolog|anatomopatolog|permissao de uso|triagem neonatal|microchip|cessao onerosa|esterilizacao cirurgica|fornecimento e instalacao|ltcat|inspecao predial|vazamento|microcredito|funcoes de tecnicos de enfermagem|apoio as vitimas|exames patologicos|citopatolog|aluguel social|servicos nao medicos|plano coletivo empresarial|plano privado de assistencia|avaliacao de imove|imovel rural|licenciamento ambiental|publicidade|seguranca do trabalho|copias de prontuario|acolhimento (de )?institucional|corrida de rua|alarmes|nivel serico|violinista|protecao radiologica|blindagem radiologica|dosimetria|instituic(ao|oes) financeir|comunidade terapeutica|clube de beneficios|combate a incendio|exames? medicos? periodicos|avaliacao dos imove|bens imove|consignacao de materia|fios cirurgicos|armacoes|estomaterap|servicos educacionais|entidades educacionais|comprev|agente de integracao|integracao de estagio|programa de estagio|estagios? curricular|campo cirurgico|avental|papel grau|residencia(l)? terapeutic|residencia inclusiva|moradia (protegida|assistida)|funerar|aldir blanc|mascara cirurgic|dependencia quimica|consignado|ar condicionado|equoterapia|pincas? de biopsia|inspecao medica do servidor|inspecao de saude|familia acolhedora|coffee break|cirurgiao.?dentista|pulseiras? de identificacao|\bavcb\b|controle integrado de pragas|receituario|internacao compulsoria|insalubridade|riscos psicossociais|campeonato|carrinho postural|mascara descartavel|tapetes? higienic|materiais (medicos|cirurgicos|ortopedicos|p/)|fio cirurgic|junta medica|servicos bancarios|folha de pagamento|impressao e encadernacao|programas? de estagio|pericia, laudo e avaliacao|laudo arboreo|desentupimento|radiografias odontolog|fitossanit|arvores?\b|arborea|tomografia sonica|poupatempo|esgoto|estacionamento rotativo|persiana|assinaturas? (digitais|da revista)|receptivo turistico|producao audiovisual|atadura|toalha cirurgica|kit (cirurgico|de medicina nuclear|medicina nuclear)|microscopio|placa eletrocirurgica|ancora de sutura|calcado ortopedico|cateter(es)? (uretral|hidrofilic)|tela cirurgica|implantes cirurgicos|balancas?\b|conselheiros municipais|recepcionista|tecnologos em radiologia|credenciamento de tecnicos? em radiologia|plantao de sobreaviso de tecnico em radiologia|laudo radiometrico|laudo de acessibilidade|outsourcing de impressao|seguranca e medicina do trabalho|cimento (para uso )?ortopedico')

def e_servico_medico(texto):
    t = norm(texto)
    return bool(INCLUI.search(t)) and not EXCLUI.search(t)
