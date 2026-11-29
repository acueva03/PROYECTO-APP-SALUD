"""Tests de alarmas_nativas.js (P5, bloque A: notificaciones locales de las alarmas).
Ejecutar desde backend/:  python3 -m unittest test_alarmas_nativas -v

Cómo funcionan:
  - El código a probar es JavaScript (frontend/static/alarmas_nativas.js), así que cada prueba lo ejecuta con Node.js
    en un entorno aislado y SIMULA Capacitor (el plugin de notificaciones), la red y conexion.js.
  - La prueba describe un escenario (alarmas, permisos, pasos), Node lo ejecuta y devuelve qué se programó, qué se
    canceló, a qué rutas se llamó, etc. Aquí, en Python, se comprueba ese resultado.
  - Necesita Node.js 18 o superior instalado. Si no está, las pruebas se saltan (no fallan).
  - No usa base de datos, ni la app Flask, ni el navegador.
OJO: comprueban la LÓGICA. Que el móvil suene de verdad solo se comprueba en un móvil real
(ver doc/Riesgo-3.12-Notificaciones-locales.md)."""
import json
import os
import re
import shutil
import subprocess
import unittest
from datetime import date, datetime, timedelta

RUTA_MODULO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'frontend', 'static', 'alarmas_nativas.js')

# ---------------------------------------------------------------------------
# Programa de Node que ejecuta un escenario. Es el "navegador falso": carga alarmas_nativas.js tal cual,
# le da un Capacitor/plugin simulado, una red simulada y un conexion.js simulado, y devuelve lo ocurrido.
# ---------------------------------------------------------------------------
EJECUTOR_NODE = r"""
const fs = require('fs');
const vm = require('vm');
const esc = JSON.parse(process.env.ESCENARIO);
const codigo = fs.readFileSync(process.env.RUTA_MODULO, 'utf8');

// ---- Plugin LocalNotifications simulado ----
const cfg = esc.plugin || {};
const p = {
  permiso: cfg.permiso || 'granted', exactas: cfg.exactas || 'granted', concede: cfg.concede !== false,
  pendientes: new Map((cfg.pendientes || []).map(n => [n.id, n])), entregadas: cfg.entregadas || [],
  llamadas: [], retiradas: [], listeners: {}, canal: null, tipos: null
};
p.checkPermissions = async () => ({ display: p.permiso });
p.requestPermissions = async () => { p.llamadas.push(['requestPermissions']); p.permiso = p.concede ? 'granted' : 'denied'; return { display: p.permiso }; };
p.checkExactNotificationSetting = async () => ({ exact_alarm: p.exactas });
p.changeExactNotificationSetting = async () => { p.llamadas.push(['changeExactNotificationSetting']); return { exact_alarm: 'granted' }; };
p.createChannel = async (c) => { p.canal = c; };
p.registerActionTypes = async (t) => { p.tipos = t; };
p.addListener = (nombre, fn) => { p.listeners[nombre] = fn; return Promise.resolve({ remove() {} }); };
p.getPending = async () => ({ notifications: [...p.pendientes.values()] });
p.schedule = async ({ notifications }) => {
  p.llamadas.push(['schedule', [...notifications].map(n => n.id)]);
  notifications.forEach(n => p.pendientes.set(n.id, n));
};
p.cancel = async ({ notifications }) => {
  p.llamadas.push(['cancel', [...notifications].map(n => n.id)]);
  notifications.forEach(n => p.pendientes.delete(n.id));
};
p.getDeliveredNotifications = async () => ({ notifications: p.entregadas });
p.removeDeliveredNotifications = async ({ notifications }) => {
  const ids = [...notifications].map(n => n.id);
  p.retiradas.push(...ids);
  p.entregadas = p.entregadas.filter(e => !ids.includes(e.id));
};

// ---- Página y conexion.js simulados ----
const elementos = {
  'aviso-alarmas-nativas': { hidden: true },
  'texto-alarmas-nativas': { textContent: '' },
  'btn-alarmas-nativas': { textContent: '', onclick: null }
};
const registro = [];
const llamadasRed = [];
const bridgeAlarmas = esc.alarmasBridge || [];
const ventana = {
  Capacitor: esc.nativo ? { isNativePlatform: () => true, getPlatform: () => 'android', Plugins: { LocalNotifications: p } } : undefined,
  ConexionAlarmas: {
    cargadas: () => true,
    buscar: (t, d) => bridgeAlarmas.find(a => a.titulo === t && (a.dosis || '') === (d || '')) || null,
    marcarGestionada: (id) => registro.push(['marcarGestionada', id]),
    reabrir: (id) => registro.push(['reabrir', id]),
    cerrarAviso: (t, d) => registro.push(['cerrarAviso', t, d]),
    recargar: async () => { registro.push(['recargar']); }
  }
};
const documento = { hidden: false, getElementById: (id) => elementos[id] || null, addEventListener() {} };
const red = async (url, opciones = {}) => {
  const clave = (opciones.method || 'GET') + ' ' + url;
  llamadasRed.push({ clave, cuerpo: opciones.body ? JSON.parse(opciones.body) : null });
  if (!(clave in (esc.rutas || {}))) return { ok: false, status: 404, json: async () => ({ error: 'sin ruta: ' + clave }) };
  return { ok: true, status: 200, json: async () => esc.rutas[clave] };
};
const contexto = vm.createContext({ window: ventana, document: documento, fetch: red, console, setTimeout, clearTimeout, AbortController });
vm.runInContext(codigo, contexto);
const API = ventana.AlarmasNativas;
const fechaLocal = (d) => {
  const z = (n) => String(n).padStart(2, '0');
  return d.getFullYear() + '-' + z(d.getMonth() + 1) + '-' + z(d.getDate()) + 'T' + z(d.getHours()) + ':' + z(d.getMinutes());
};
const ahoraDe = (texto) => vm.runInContext('new Date(' + JSON.stringify(texto) + ')', contexto);

async function ejecutarPaso(paso) {
  switch (paso.op) {
    case 'iniciar': await API.iniciar(); return null;
    case 'sincronizar': await API.sincronizar(paso.alarmas); return null;
    case 'alCrearAlarma': await API.alCrearAlarma(); return null;
    case 'alConfirmar': await API.alConfirmar(paso.aviso); return null;
    case 'accion': { const inicio = Date.now(); await API._alAccion({ actionId: paso.actionId, notification: paso.notification }); return { inicio_ms: inicio }; }
    case 'recibir': await API._alRecibir(paso.notificacion); return null;
    case 'clickBanner': elementos['btn-alarmas-nativas'].onclick(); await new Promise(r => setTimeout(r, 20)); return null;
    case 'limpiarLlamadas': p.llamadas.length = 0; return null;
    case 'agregarPendiente': p.pendientes.set(paso.notificacion.id, paso.notificacion); return null;
    case 'construir': return API.puras.construirNotificaciones(paso.alarmas, ahoraDe(paso.ahora));
    case 'dias': return [0, 1, 2, 3, 4, 5, 6].map(API.puras.diaCapacitor);
    case 'ids': { const id = API.puras.idNotificacion(paso.alarmaId, paso.slot); return { id, alarma: API.puras.alarmaDeId(id), slot: API.puras.slotDeId(id) }; }
    case 'firmas': return paso.listas.map(l => API.puras.firma(API.puras.construirNotificaciones(l, ahoraDe(paso.ahora))[0]));
    default: throw new Error('paso desconocido: ' + paso.op);
  }
}

(async () => {
  const pasos = [];
  for (const paso of esc.pasos) {
    let retorno = null, error = null;
    try { retorno = await ejecutarPaso(paso); } catch (e) { error = String((e && e.stack) || e); }
    pasos.push({ retorno, error, pendientes: p.pendientes.size });
  }
  const salida = {
    pasos,
    activo: API.activo,
    plugin: { pendientes: [...p.pendientes.values()], llamadas: p.llamadas, retiradas: p.retiradas, canal: p.canal, tipos: p.tipos, listeners: Object.keys(p.listeners) },
    registro, red: llamadasRed,
    banner: { hidden: elementos['aviso-alarmas-nativas'].hidden, texto: elementos['texto-alarmas-nativas'].textContent,
              tieneBoton: typeof elementos['btn-alarmas-nativas'].onclick === 'function' }
  };
  // Las fechas salen como { local: 'AAAA-MM-DDTHH:MM', ms: ... } para comparar sin líos de zona horaria
  console.log(JSON.stringify(salida, function (clave, valor) {
    const crudo = this[clave];
    if (Object.prototype.toString.call(crudo) === '[object Date]') return { local: fechaLocal(crudo), ms: crudo.getTime() };
    return valor;
  }));
})();
"""

AHORA = '2026-11-27T09:00:00'      # viernes 27/11/2026, 09:00 (hora local): fecha fija para las pruebas de las funciones puras
EXTRA = {'alarmaId': 3, 'titulo': 'Pastilla', 'dosis': '500 mg'}


def alarma(**cambios):
    a = {'id': 3, 'titulo': 'Pastilla', 'dosis': '500 mg', 'hora': '10:30', 'fecha': '2026-11-27',
         'es_repetitiva': False, 'activa': True, 'dias': []}
    a.update(cambios)
    return a


def hoy_local():
    return date.today().isoformat()


def alarma_hoy(**cambios):
    """La sincronización usa el reloj REAL, así que en esas pruebas la alarma empieza hoy."""
    return alarma(fecha=hoy_local(), **cambios)


@unittest.skipUnless(shutil.which('node'), 'Node.js no está instalado: se saltan los tests de alarmas_nativas.js')
class BaseNodo(unittest.TestCase):
    def ejecutar(self, pasos, nativo=True, plugin=None, rutas=None, alarmas_bridge=None):
        """Ejecuta el escenario en Node y devuelve lo ocurrido (ver EJECUTOR_NODE)."""
        escenario = {'pasos': pasos, 'nativo': nativo, 'plugin': plugin or {}, 'rutas': rutas or {},
                     'alarmasBridge': alarmas_bridge or []}
        entorno = {**os.environ, 'ESCENARIO': json.dumps(escenario), 'RUTA_MODULO': os.path.abspath(RUTA_MODULO)}
        r = subprocess.run(['node', '-'], input=EJECUTOR_NODE, capture_output=True, text=True,
                           encoding='utf-8', env=entorno, timeout=60)
        if r.returncode != 0:
            self.fail('Node falló:\n' + r.stderr)
        resultado = json.loads(r.stdout)
        for paso in resultado['pasos']:
            self.assertIsNone(paso['error'], paso['error'])         # ningún paso debe lanzar una excepción
        return resultado

    def construir(self, alarmas):
        return self.ejecutar([{'op': 'construir', 'alarmas': alarmas, 'ahora': AHORA}])['pasos'][0]['retorno']

    def ids_pendientes(self, res):
        return sorted(n['id'] for n in res['plugin']['pendientes'])


# ---------------------------------------------------------------------------
# Funciones puras
# ---------------------------------------------------------------------------
class TestFuncionesPuras(BaseNodo):
    def test_dia_de_la_semana_de_python_a_capacitor(self):
        # Python: lunes=0 ... domingo=6.  Capacitor: domingo=1 ... sábado=7
        r = self.ejecutar([{'op': 'dias'}], nativo=False)
        self.assertEqual(r['pasos'][0]['retorno'], [2, 3, 4, 5, 6, 7, 1])

    def test_el_id_de_la_notificacion_guarda_alarma_y_slot(self):
        r = self.ejecutar([{'op': 'ids', 'alarmaId': 123, 'slot': 7}], nativo=False)['pasos'][0]['retorno']
        self.assertEqual(r, {'id': 1237, 'alarma': 123, 'slot': 7})

    def test_alarma_de_una_vez_futura(self):
        (n,) = self.construir([alarma()])
        self.assertEqual(n['id'], 30)
        self.assertEqual(n['channelId'], 'alarmas')
        self.assertEqual(n['body'], 'Dosis: 500 mg')
        self.assertEqual(n['schedule']['at']['local'], '2026-11-27T10:30')
        self.assertTrue(n['schedule']['allowWhileIdle'])
        self.assertEqual(n['extra'], EXTRA)

    def test_sin_dosis_el_cuerpo_es_generico(self):
        (n,) = self.construir([alarma(dosis='')])
        self.assertEqual(n['body'], 'Es la hora de tu recordatorio')

    def test_no_se_programa_si_esta_pasada_desactivada_eliminada_o_rara(self):
        casos = {'ya pasó hoy': alarma(hora='08:00'), 'desactivada': alarma(activa=False),
                 'eliminada': alarma(eliminada=True), 'hora mal': alarma(hora='9:5'), 'sin fecha': alarma(fecha=None)}
        for nombre, a in casos.items():
            self.assertEqual(self.construir([a]), [], nombre)

    def test_diaria_ya_empezada_se_repite_cada_dia(self):
        (n,) = self.construir([alarma(es_repetitiva=True, hora='08:00')])
        self.assertEqual(n['schedule']['on'], {'hour': 8, 'minute': 0})
        self.assertNotIn('at', n['schedule'])

    def test_lunes_a_viernes_una_por_dia(self):
        lista = self.construir([alarma(es_repetitiva=True, dias=[0, 1, 2, 3, 4])])
        self.assertEqual([n['schedule']['on']['weekday'] for n in lista], [2, 3, 4, 5, 6])
        self.assertEqual([n['id'] for n in lista], [32, 33, 34, 35, 36])
        self.assertTrue(all(n['schedule']['on']['hour'] == 10 and n['schedule']['on']['minute'] == 30 for n in lista))

    def test_sabado_y_domingo_el_domingo_es_el_dia_1(self):
        lista = self.construir([alarma(es_repetitiva=True, dias=[5, 6])])
        self.assertEqual(sorted(n['schedule']['on']['weekday'] for n in lista), [1, 7])

    def test_siete_dias_equivale_a_diaria_y_los_repetidos_no_duplican(self):
        self.assertEqual(len(self.construir([alarma(es_repetitiva=True, dias=[0, 1, 2, 3, 4, 5, 6])])), 1)
        self.assertEqual(len(self.construir([alarma(es_repetitiva=True, dias=[0, 0, 2])])), 2)

    def test_repetitiva_que_aun_no_ha_empezado_solo_programa_la_primera(self):
        (n,) = self.construir([alarma(es_repetitiva=True, fecha='2026-11-30', dias=[0])])
        self.assertNotIn('on', n['schedule'])                    # no se repite antes de tiempo
        self.assertEqual(n['schedule']['at']['local'], '2026-11-30T10:30')

    def test_la_huella_cambia_si_cambia_algo_y_no_si_no(self):
        f = self.ejecutar([{'op': 'firmas', 'ahora': AHORA, 'listas': [
            [alarma()], [alarma()], [alarma(hora='11:00')], [alarma(dosis='1 g')]]}], nativo=False)['pasos'][0]['retorno']
        self.assertEqual(f[0], f[1])
        self.assertNotEqual(f[0], f[2])
        self.assertNotEqual(f[0], f[3])


# ---------------------------------------------------------------------------
# Arranque, permisos y sincronización con el sistema
# ---------------------------------------------------------------------------
class TestSincronizacion(BaseNodo):
    def test_al_arrancar_prepara_el_canal_y_los_botones(self):
        r = self.ejecutar([{'op': 'iniciar'}])
        canal = r['plugin']['canal']
        self.assertEqual((canal['id'], canal['importance'], canal['sound'], canal['vibration']), ('alarmas', 5, 'alarma.mp3', True))
        self.assertEqual([a['id'] for a in r['plugin']['tipos']['types'][0]['actions']], ['ya-lo-hice', 'posponer'])
        self.assertEqual(sorted(r['plugin']['listeners']), ['localNotificationActionPerformed', 'localNotificationReceived'])
        self.assertTrue(r['activo'])

    def test_programa_las_alarmas_nuevas(self):
        futura = datetime.now() + timedelta(hours=1)
        a = alarma(fecha=futura.date().isoformat(), hora=futura.strftime('%H:%M'))
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': [a]}])
        self.assertEqual(self.ids_pendientes(r), [30])

    def test_sincronizar_dos_veces_lo_mismo_no_toca_nada(self):
        lista = [alarma_hoy(es_repetitiva=True, hora='08:00')]
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': lista}, {'op': 'limpiarLlamadas'},
                           {'op': 'sincronizar', 'alarmas': lista}])
        self.assertEqual(r['plugin']['llamadas'], [])            # no se pierde ninguna alarma al sincronizar

    def test_al_cambiar_la_hora_solo_se_reprograma_esa_alarma(self):
        antes = [alarma_hoy(id=1, es_repetitiva=True, hora='08:00'), alarma_hoy(id=2, es_repetitiva=True, hora='09:00')]
        despues = [alarma_hoy(id=1, es_repetitiva=True, hora='08:00'), alarma_hoy(id=2, es_repetitiva=True, hora='09:30')]
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': antes}, {'op': 'limpiarLlamadas'},
                           {'op': 'sincronizar', 'alarmas': despues}])
        self.assertEqual(r['plugin']['llamadas'], [['cancel', [20]], ['schedule', [20]]])
        n20 = next(n for n in r['plugin']['pendientes'] if n['id'] == 20)
        self.assertEqual(n20['schedule']['on']['minute'], 30)

    def test_al_desactivar_una_alarma_se_cancela_su_notificacion(self):
        activa = alarma_hoy(es_repetitiva=True, dias=[0, 1], hora='08:00')
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': [activa]},
                           {'op': 'sincronizar', 'alarmas': [{**activa, 'activa': False}]}])
        self.assertEqual(r['pasos'][0]['pendientes'], 2)
        self.assertEqual(r['pasos'][1]['pendientes'], 0)

    def test_el_recordatorio_pospuesto_se_respeta_mientras_la_alarma_sigue_activa(self):
        lista = [alarma_hoy(es_repetitiva=True, hora='08:00')]
        pospuesta = {'id': 39, 'title': 'Pastilla', 'extra': {'alarmaId': 3, 'pospuesta': True}}
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': lista}, {'op': 'agregarPendiente', 'notificacion': pospuesta},
                           {'op': 'sincronizar', 'alarmas': lista}, {'op': 'sincronizar', 'alarmas': []}])
        self.assertEqual(r['pasos'][2]['pendientes'], 2)          # la alarma y su pospuesta siguen
        self.assertEqual(r['pasos'][3]['pendientes'], 0)          # sin alarma, se cancela todo

    def test_sin_permiso_no_programa_nada_y_enseña_el_aviso_con_su_boton(self):
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': [alarma_hoy(es_repetitiva=True, hora='08:00')]}],
                          plugin={'permiso': 'denied'})
        self.assertEqual(r['plugin']['pendientes'], [])
        self.assertFalse(r['banner']['hidden'])
        self.assertIn('notificaciones', r['banner']['texto'])
        self.assertTrue(r['banner']['tieneBoton'])

    def test_con_permiso_pero_sin_alarmas_exactas_lleva_a_los_ajustes(self):
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': [alarma_hoy(es_repetitiva=True, hora='08:00')]},
                           {'op': 'clickBanner'}], plugin={'exactas': 'denied'})
        self.assertIn('Alarmas y recordatorios', r['banner']['texto'])
        self.assertEqual(r['plugin']['llamadas'][-1], ['changeExactNotificationSetting'])

    def test_con_todo_concedido_no_molesta_con_ningun_aviso(self):
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': [alarma_hoy(es_repetitiva=True, hora='08:00')]}])
        self.assertTrue(r['banner']['hidden'])

    def test_sin_alarmas_tampoco_molesta_aunque_falte_el_permiso(self):
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': []}], plugin={'permiso': 'denied'})
        self.assertTrue(r['banner']['hidden'])

    def test_al_crear_una_alarma_pide_el_permiso_y_si_se_concede_programa(self):
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': [alarma_hoy(es_repetitiva=True, hora='08:00')]},
                           {'op': 'alCrearAlarma'}], plugin={'permiso': 'prompt', 'concede': True})
        self.assertEqual(r['pasos'][0]['pendientes'], 0)          # aún sin permiso
        self.assertIn(['requestPermissions'], r['plugin']['llamadas'])
        self.assertEqual(r['pasos'][1]['pendientes'], 1)

    def test_si_el_paciente_rechaza_el_permiso_se_le_indica_como_activarlo(self):
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': [alarma_hoy(es_repetitiva=True, hora='08:00')]},
                           {'op': 'alCrearAlarma'}], plugin={'permiso': 'prompt', 'concede': False})
        self.assertEqual(r['plugin']['pendientes'], [])
        self.assertIn('Ajustes del móvil', r['banner']['texto'])

    def test_en_un_navegador_normal_todo_es_inofensivo(self):
        r = self.ejecutar([{'op': 'sincronizar', 'alarmas': [alarma()]}, {'op': 'alCrearAlarma'},
                           {'op': 'alConfirmar', 'aviso': {'titulo': 'Pastilla', 'dosis': '500 mg'}}], nativo=False)
        self.assertFalse(r['activo'])
        self.assertEqual(r['plugin']['llamadas'], [])


# ---------------------------------------------------------------------------
# Tocar la notificación y sus botones
# ---------------------------------------------------------------------------
class TestBotonesDeLaNotificacion(BaseNodo):
    def accion(self, actionId, notificacion=None):
        return [{'op': 'iniciar'}, {'op': 'limpiarLlamadas'},
                {'op': 'accion', 'actionId': actionId, 'notification': notificacion or {'id': 30, 'extra': EXTRA}}]

    def test_ya_lo_hice_con_la_alarma_vencida_registra_y_confirma(self):
        ayer = (date.today() - timedelta(days=1)).isoformat()
        r = self.ejecutar(self.accion('ya-lo-hice'), rutas={
            'GET /api/mis-alarmas?todas=1': [alarma(fecha=ayer, hora='08:00', es_repetitiva=True)],
            'POST /api/alarmas/3/sonada': {'registro_id': 77},
            'POST /api/tomas/77/confirmar': {'mensaje': 'ok'}})
        self.assertEqual([c['clave'] for c in r['red']],
                         ['GET /api/mis-alarmas?todas=1', 'POST /api/alarmas/3/sonada', 'POST /api/tomas/77/confirmar'])
        sonada = r['red'][1]['cuerpo']
        self.assertEqual(sonada['fecha_prevista'], ayer)         # la fecha que tenía la alarma en el servidor
        self.assertRegex(sonada['hora_local'], r'^\d\d:\d\d$')
        self.assertEqual(r['registro'], [['cerrarAviso', 'Pastilla', '500 mg'], ['recargar']])

    def test_ya_lo_hice_si_la_app_ya_registro_la_toma_confirma_las_pendientes(self):
        r = self.ejecutar(self.accion('ya-lo-hice'), rutas={
            'GET /api/mis-alarmas?todas=1': [alarma(activa=False)],
            'GET /api/mis-tomas-pendientes': [{'toma_id': 5, 'titulo': 'Pastilla', 'dosis': '500 mg'},
                                              {'toma_id': 6, 'titulo': 'Otra', 'dosis': ''}],
            'POST /api/tomas/5/confirmar': {}})
        self.assertEqual([c['clave'] for c in r['red']],
                         ['GET /api/mis-alarmas?todas=1', 'GET /api/mis-tomas-pendientes', 'POST /api/tomas/5/confirmar'])

    def test_ya_lo_hice_limpia_la_bandeja_y_cancela_la_pospuesta(self):
        r = self.ejecutar(self.accion('ya-lo-hice'), rutas={
            'GET /api/mis-alarmas?todas=1': [alarma(activa=False)], 'GET /api/mis-tomas-pendientes': []},
            plugin={'entregadas': [{'id': 30}, {'id': 99}],
                    'pendientes': [{'id': 39, 'extra': {'alarmaId': 3, 'pospuesta': True}}]})
        self.assertIn(30, r['plugin']['retiradas'])
        self.assertNotIn(99, r['plugin']['retiradas'])            # no toca las notificaciones de otras alarmas
        self.assertEqual(r['plugin']['pendientes'], [])

    def test_si_la_red_falla_no_se_rompe_nada_ni_se_avisa_de_algo_que_no_ocurrio(self):
        r = self.ejecutar(self.accion('ya-lo-hice'), rutas={})    # todas las rutas dan 404
        self.assertEqual(r['registro'], [])

    def test_posponer_programa_una_notificacion_nueva_dentro_de_10_minutos(self):
        r = self.ejecutar(self.accion('posponer'))
        n = next(n for n in r['plugin']['pendientes'] if n['id'] == 39)    # slot 9 de la alarma 3
        minutos = (n['schedule']['at']['ms'] - r['pasos'][2]['retorno']['inicio_ms']) / 60000
        self.assertTrue(9.9 < minutos < 10.1, minutos)
        self.assertTrue(n['extra']['pospuesta'])
        self.assertIn('pospuesto', n['body'].lower())
        self.assertEqual(r['registro'], [['marcarGestionada', 3], ['cerrarAviso', 'Pastilla', '500 mg'], ['recargar']])

    def test_tocar_la_notificacion_sin_boton_no_hace_nada_aqui(self):
        # Lo gestiona conexion.js: enseña el aviso con sus botones y registra la toma
        r = self.ejecutar(self.accion('tap'))
        self.assertEqual((r['plugin']['llamadas'], r['red'], r['registro']), ([], [], []))

    def test_las_notificaciones_que_no_son_nuestras_se_ignoran(self):
        r = self.ejecutar([{'op': 'iniciar'},
                           {'op': 'accion', 'actionId': 'ya-lo-hice', 'notification': {'id': 1, 'extra': {}}},
                           {'op': 'accion', 'actionId': 'ya-lo-hice', 'notification': {'id': 1}}])
        self.assertEqual(r['red'], [])

    def test_con_la_app_abierta_la_notificacion_recibida_se_quita_de_la_bandeja(self):
        r = self.ejecutar([{'op': 'iniciar'}, {'op': 'recibir', 'notificacion': {'id': 30, 'extra': EXTRA}}])
        self.assertEqual(r['plugin']['retiradas'], [30])
        self.assertEqual(r['registro'], [])

    def test_una_pospuesta_con_la_app_abierta_reabre_el_aviso_y_no_se_quita_de_la_bandeja(self):
        r = self.ejecutar([{'op': 'iniciar'}, {'op': 'recibir', 'notificacion': {'id': 39, 'extra': {**EXTRA, 'pospuesta': True}}}])
        self.assertEqual(r['registro'], [['reabrir', 3]])
        self.assertEqual(r['plugin']['retiradas'], [])            # queda como respaldo por si la web no puede enseñar el aviso

    def test_al_confirmar_un_aviso_en_pantalla_se_limpia_la_notificacion_de_esa_alarma(self):
        r = self.ejecutar([{'op': 'iniciar'}, {'op': 'alConfirmar', 'aviso': {'titulo': 'Pastilla', 'dosis': '500 mg'}}],
                          plugin={'entregadas': [{'id': 30}],
                                  'pendientes': [{'id': 39, 'extra': {'alarmaId': 3, 'pospuesta': True}}]},
                          alarmas_bridge=[alarma()])
        self.assertIn(30, r['plugin']['retiradas'])
        self.assertEqual(r['plugin']['pendientes'], [])


if __name__ == '__main__':
    unittest.main()