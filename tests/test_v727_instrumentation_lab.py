from jarvis.instrumentation_lab_v727 import status, channel_contract, validate_series

def test_catalog_and_platforms():
    s=status(); assert {'arduino','esp32','raspberry_pi'} == set(s['platforms'])
    assert 'GPIO, USB e portas seriais' in s['disabled']

def test_channel_contract():
    r=channel_contract({'name':'temperatura_demo','sensor_type':'temperature','platform':'esp32','interface':'i2c_concept','unit':'°C'})
    assert r['physical_connection'] is False
    assert r['channel']['platform_label']=='ESP32'

def test_rejects_incompatible_interface():
    try: channel_contract({'name':'teste','sensor_type':'humidity','platform':'arduino','interface':'spi_concept','unit':'%RH'})
    except ValueError: pass
    else: raise AssertionError('Interface incompatível deveria ser rejeitada')

def test_series_validation():
    r=validate_series({'channel_name':'temp_demo','unit':'°C','values':[1,2,3,4]})
    assert r['count']==4 and r['mean']==2.5 and r['values_are_physical_measurements'] is False

def test_series_rejects_nan_and_boolean():
    for vals in ([1,float('nan')],[True,2]):
        try: validate_series({'channel_name':'x1','values':vals})
        except ValueError: pass
        else: raise AssertionError('Valor inválido deveria ser rejeitado')
