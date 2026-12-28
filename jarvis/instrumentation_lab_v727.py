"""JARVIS 7.27: virtual instrumentation and acquisition contracts.
Software-only catalog and synthetic channel validation; no physical I/O.
"""
from __future__ import annotations
import math

SENSORS = {
 "temperature": {"label":"Temperatura", "quantity":"temperatura", "unit_examples":["°C", "K"], "interfaces":["analog_concept", "i2c_concept", "one_wire_concept"], "notes":"Família de sensores; faixa, precisão e calibração dependem do componente e da folha de dados."},
 "humidity": {"label":"Umidade relativa", "quantity":"umidade relativa", "unit_examples":["%RH"], "interfaces":["i2c_concept", "digital_concept"], "notes":"Não confundir umidade relativa com teor de água de uma amostra."},
 "pressure": {"label":"Pressão", "quantity":"pressão", "unit_examples":["Pa", "kPa", "bar"], "interfaces":["analog_concept", "i2c_concept", "spi_concept"], "notes":"Faixa e compatibilidade dependem do sensor e do meio de medição."},
 "light": {"label":"Intensidade luminosa", "quantity":"iluminância ou sinal relativo", "unit_examples":["lux", "a.u."], "interfaces":["i2c_concept", "analog_concept"], "notes":"A grandeza depende da tecnologia e da calibração."},
 "mass": {"label":"Massa (conceitual)", "quantity":"massa", "unit_examples":["g", "kg"], "interfaces":["bridge_concept", "digital_concept"], "notes":"Exige sistema de medição apropriado; este catálogo não fornece projeto elétrico."},
 "ph": {"label":"pH (conceitual)", "quantity":"pH", "unit_examples":["pH"], "interfaces":["analog_concept"], "notes":"Medição requer calibração e avaliação de adequação do sensor ao contexto; sem protocolo laboratorial."}
}
INTERFACES = {"analog_concept":"Canal analógico (conceitual)", "digital_concept":"Canal digital (conceitual)", "i2c_concept":"Barramento I²C (conceitual)", "spi_concept":"Barramento SPI (conceitual)", "one_wire_concept":"Barramento 1-Wire (conceitual)", "bridge_concept":"Interface de ponte (conceitual)"}
PLATFORMS = {"arduino":"Arduino", "esp32":"ESP32", "raspberry_pi":"Raspberry Pi"}

def status():
 return {"module":"JARVIS 7.27 Virtual Instrumentation & Data Acquisition Lab", "available":True, "sensors":SENSORS, "interfaces":INTERFACES, "platforms":PLATFORMS, "capabilities":["catálogo descritivo de famílias de sensores", "contrato lógico de canais de aquisição", "registro de metadados de calibração", "validação de séries sintéticas", "estrutura de painel de telemetria"], "disabled":["GPIO, USB e portas seriais", "rádio e rede de dispositivos", "alimentação ou acionamento elétrico", "controle de bombas, aquecedores, motores ou válvulas", "aquisição física e calibração automática"], "evidence_note":"Catálogo educacional. Não constitui especificação de compra, circuito, faixa operacional nem recomendação para uso laboratorial real."}

def channel_contract(d):
 name=str(d.get('name','')).strip(); sensor=d.get('sensor_type'); platform=d.get('platform'); interface=d.get('interface'); unit=str(d.get('unit','')).strip()
 if not 2<=len(name)<=80: raise ValueError('Nome do canal deve ter entre 2 e 80 caracteres.')
 if sensor not in SENSORS: raise ValueError('Tipo de sensor não reconhecido.')
 if platform not in PLATFORMS: raise ValueError('Plataforma não reconhecida.')
 if interface not in SENSORS[sensor]['interfaces']: raise ValueError('Interface não listada para esta família de sensor.')
 if unit not in SENSORS[sensor]['unit_examples']: raise ValueError('Unidade deve pertencer aos exemplos documentais deste sensor.')
 return {"mode":"virtual_channel_contract", "channel":{"name":name,"sensor_type":sensor,"sensor_label":SENSORS[sensor]['label'],"platform":platform,"platform_label":PLATFORMS[platform],"interface":interface,"interface_label":INTERFACES[interface],"unit":unit}, "metadata_required":["identificação do sensor e revisão da folha de dados", "faixa e precisão declaradas pelo fabricante", "método e data de calibração, quando aplicável", "condições ambientais e contexto da medição", "origem e classe de evidência dos dados"], "physical_connection":False, "note":"Contrato lógico para documentação e simulação. Não é pinout, esquema elétrico ou garantia de compatibilidade."}

def validate_series(d):
 channel=str(d.get('channel_name','')).strip(); values=d.get('values'); unit=str(d.get('unit','')).strip()
 if not 2<=len(channel)<=80: raise ValueError('Nome do canal inválido.')
 if not isinstance(values,list) or not 1<=len(values)<=500: raise ValueError('Informe de 1 a 500 valores numéricos.')
 clean=[]
 for v in values:
  if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or abs(v)>1e12: raise ValueError('Série contém valor não numérico, não finito ou fora do limite.')
  clean.append(float(v))
 mean=sum(clean)/len(clean)
 return {"mode":"series_metadata_validation", "channel_name":channel,"unit":unit,"count":len(clean),"minimum":min(clean),"maximum":max(clean),"mean":round(mean,8),"range":round(max(clean)-min(clean),8),"values_are_physical_measurements":False,"note":"Validação aritmética. A origem dos valores não é verificada; classifique-os como sintéticos ou fornecidos pelo usuário e documente método e calibração."}
