// alarmas_nativas.js (P5, bloque A): alarmas de medicación como NOTIFICACIONES LOCALES del sistema.
// Resuelve el riesgo 3.12 (las alarmas solo sonaban con la pantalla abierta): Android programa las
// notificaciones aunque la app esté cerrada o el móvil bloqueado, y las conserva al reiniciar.
//
// SOLO hace algo dentro de la app móvil (Capacitor). En un navegador normal todas las funciones
// no hacen nada, así que el flujo de conexion.js no cambia.
//
// Cómo encaja con conexion.js (que NO se reescribe: solo se le añaden unas llamadas, ver las instrucciones):
//   - cargarAlarmas()  -> sincronizar(alarmas): programa/actualiza las notificaciones en el sistema.
//   - Tocar la notificación abre la app y conexion.js (comprobarAlarmas) enseña el aviso y llama a /sonada.
//   - Botones de la notificación «Ya lo hice» y «Posponer 10 min»: se gestionan aquí (alAccion).
//   - Puente inverso: window.ConexionAlarmas (se define al final de conexion.js).
// Necesita errores.js (window.AppErrores). Va DESPUÉS de conexion.js en paciente.html.
// Pruebas: backend/test_alarmas_nativas.py  (python -m unittest test_alarmas_nativas -v)
(() => {
    // ===================================================================
    // CONSTANTES
    // ===================================================================
    const CANAL_ID = 'alarmas';             // canal de Android con sonido de alarma, vibración e importancia máxima
    const TIPO_ACCIONES = 'ALARMA';         // grupo de botones que llevan las notificaciones
    const ACCION_HECHO = 'ya-lo-hice';
    const ACCION_POSPONER = 'posponer';
    const POSPONER_MIN = 10;
    const SLOT_POSPUESTA = 9;               // id = alarma.id * 10 + slot. Slots 0-8: alarma normal; 9: recordatorio pospuesto
    const TIMEOUT_MS = 4000;

    const $ = (id) => document.getElementById(id);

    // ===================================================================
    // ACCESO A CAPACITOR (todo con comprobaciones: en un navegador no existe)
    // ===================================================================
    let pluginCache = null;

    function esNativo() {
        const c = window.Capacitor;
        return !!(c && typeof c.isNativePlatform === 'function' && c.isNativePlatform());
    }

    // La web no usa un empaquetador (los scripts los sirve Flask), así que el plugin se pide a Capacitor
    function plugin() {
        if (pluginCache) return pluginCache;
        const c = window.Capacitor;
        if (!c) return null;
        pluginCache = (c.Plugins && c.Plugins.LocalNotifications) ||
            (typeof c.registerPlugin === 'function' ? c.registerPlugin('LocalNotifications') : null);
        return pluginCache;
    }

    const puente = () => window.ConexionAlarmas || null;     // lo define conexion.js

    function registrar(contexto, error) {
        const Errores = window.AppErrores;
        if (Errores) return Errores.registrar('alarmas nativas: ' + contexto, error);
        console.error('[alarmas nativas: ' + contexto + ']', error);
        return 'codigo';
    }

    // ===================================================================
    // FUNCIONES PURAS (sin Capacitor ni red: son las que más se prueban)
    // ===================================================================
    // Python: lunes=0 ... domingo=6.  Capacitor: domingo=1 ... sábado=7.
    function diaCapacitor(diaPython) { return ((diaPython + 1) % 7) + 1; }

    // Id estable de cada notificación: el id de la alarma por 10 + el "slot" (ver SLOT_POSPUESTA)
    function idNotificacion(alarmaId, slot) { return alarmaId * 10 + slot; }
    function alarmaDeId(id) { return Math.floor(id / 10); }
    function slotDeId(id) { return id % 10; }

    function fechaISO(d) {
        return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    }
    function horaHHMM(d) {
        return String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
    }
    // Las horas son las del reloj del móvil, igual que en el resto de la app
    function momentoDe(fecha, hora) { return new Date(fecha + 'T' + hora + ':00'); }

    function cuerpoDe(alarma) {
        return alarma.dosis ? 'Dosis: ' + alarma.dosis : 'Es la hora de tu recordatorio';
    }

    // Lo que viaja dentro de cada notificación y se recupera al tocarla
    function extraDe(alarma) {
        return { alarmaId: alarma.id, titulo: alarma.titulo, dosis: alarma.dosis || '' };
    }

    // Traduce las alarmas del servidor a las notificaciones que hay que tener programadas.
    //  - Solo una vez (o aún sin empezar): una notificación en su fecha y hora ("at").
    //  - Diaria: una notificación que se repite cada día ("on": hora y minuto).
    //  - Días elegidos: una notificación repetida cada semana por cada día ("on": día de la semana, hora y minuto).
    // Las alarmas desactivadas, eliminadas o ya pasadas no generan nada.
    function construirNotificaciones(alarmas, ahora = new Date()) {
        const resultado = [];
        const hoy = fechaISO(ahora);
        for (const a of alarmas) {
            if (!a.activa || a.eliminada || !a.fecha || !/^\d\d:\d\d$/.test(a.hora || '')) continue;
            const [hora, minuto] = a.hora.split(':').map(Number);
            const base = {
                title: a.titulo, body: cuerpoDe(a), channelId: CANAL_ID,
                actionTypeId: TIPO_ACCIONES, extra: extraDe(a)
            };
            const empezada = a.fecha <= hoy;       // 'AAAA-MM-DD' se puede comparar como texto

            if (!a.es_repetitiva || !empezada) {
                // Una sola vez, o repetitiva que aún no ha empezado: solo su primera aparición
                const cuando = momentoDe(a.fecha, a.hora);
                if (isNaN(cuando) || cuando.getTime() <= ahora.getTime()) continue;
                resultado.push({ ...base, id: idNotificacion(a.id, 0), schedule: { at: cuando, allowWhileIdle: true } });
                continue;
            }

            const dias = [...new Set(a.dias || [])];
            if (dias.length === 0 || dias.length === 7) {
                resultado.push({ ...base, id: idNotificacion(a.id, 0), schedule: { on: { hour: hora, minute: minuto }, allowWhileIdle: true } });
            } else {
                for (const dia of dias) {
                    const weekday = diaCapacitor(dia);        // 1..7: también es el slot de ese día
                    resultado.push({ ...base, id: idNotificacion(a.id, weekday),
                        schedule: { on: { weekday, hour: hora, minute: minuto }, allowWhileIdle: true } });
                }
            }
        }
        return resultado;
    }

    // Huella de una notificación: si no cambia, no hace falta tocarla (así no se pierde ninguna al sincronizar)
    function firma(n) {
        const cuando = n.schedule && n.schedule.at ? new Date(n.schedule.at).toISOString() : null;
        return JSON.stringify([n.title, n.body, cuando, (n.schedule && n.schedule.on) || null, n.extra && n.extra.alarmaId]);
    }

    // ===================================================================
    // PERMISOS, CANAL Y AVISO EN PANTALLA (tarea 5.1)
    // ===================================================================
    let ultimas = [];            // últimas alarmas recibidas del servidor
    let listo = null;            // promesa de iniciar(): la sincronización espera a que el canal exista
    let accionBanner = null;

    async function permisoNotificaciones() {
        return (await plugin().checkPermissions()).display;          // 'granted' | 'denied' | 'prompt'...
    }

    // Android 12+ puede retrasar minutos las notificaciones si no se permiten las "alarmas exactas"
    async function permisoExactas() {
        try {
            return (await plugin().checkExactNotificationSetting()).exact_alarm;
        } catch (error) {
            console.warn('[alarmas nativas] este móvil no tiene el ajuste de alarmas exactas', error);
            return 'granted';
        }
    }

    // Canal de Android: sonido alarma.mp3 (en res/raw), vibración e importancia máxima (5)
    async function prepararCanal() {
        const c = window.Capacitor;
        if (typeof c.getPlatform === 'function' && c.getPlatform() !== 'android') return;
        await plugin().createChannel({
            id: CANAL_ID, name: 'Alarmas de medicación',
            description: 'Avisos de tus alarmas y medicación',
            importance: 5, visibility: 1, sound: 'alarma.mp3', vibration: true, lights: true
        });
    }

    // Enseña (o esconde) el aviso que pide permisos. Solo molesta si hay alguna alarma activa.
    async function actualizarAviso() {
        const banner = $('aviso-alarmas-nativas');
        if (!banner) return;
        const hayAlarmas = ultimas.some(a => a.activa);
        const texto = $('texto-alarmas-nativas');
        const boton = $('btn-alarmas-nativas');
        let estado = 'ok';
        if (hayAlarmas) {
            if (await permisoNotificaciones() !== 'granted') estado = 'notificaciones';
            else if (await permisoExactas() !== 'granted') estado = 'exactas';
        }
        if (estado === 'ok') { banner.hidden = true; return; }
        if (estado === 'notificaciones') {
            texto.textContent = 'Activa las notificaciones para que tus alarmas suenen aunque tengas la pantalla bloqueada o la aplicación cerrada.';
            boton.textContent = '🔔 Activar notificaciones';
            accionBanner = () => solicitarPermisos();
        } else {
            texto.textContent = 'Para que las alarmas suenen justo a su hora, permite «Alarmas y recordatorios» a esta aplicación en los ajustes del móvil.';
            boton.textContent = '⏰ Permitir alarmas exactas';
            accionBanner = async () => { await plugin().changeExactNotificationSetting(); };
        }
        boton.onclick = () => {
            Promise.resolve(accionBanner()).catch((error) => registrar('pulsar el aviso de permisos', error));
        };
        banner.hidden = false;
    }

    // Pide el permiso de notificaciones (con contexto: al crear una alarma o al pulsar el aviso)
    async function solicitarPermisos() {
        if (!esNativo()) return false;
        try {
            await listo;
            let estado = await permisoNotificaciones();
            if (estado !== 'granted') estado = (await plugin().requestPermissions()).display;
            await sincronizar(ultimas);
            if (estado !== 'granted') {
                const texto = $('texto-alarmas-nativas');
                if (texto) texto.textContent += ' Si no aparece la ventana de permiso, actívalas en Ajustes del móvil > Aplicaciones > App Salud > Notificaciones.';
            }
            return estado === 'granted';
        } catch (error) {
            registrar('pedir permiso de notificaciones', error);
            return false;
        }
    }

    // ===================================================================
    // SINCRONIZAR LAS ALARMAS CON EL SISTEMA (tarea 5.2)
    // ===================================================================
    // Compara lo que debe haber con lo que hay programado y toca SOLO lo que cambió.
    // (Cancelar todo y reprogramar podía borrar una alarma que sonaba en ese mismo segundo.)
    async function sincronizarAhora() {
        await listo;
        if (await permisoNotificaciones() === 'granted') {
            const deseadas = construirNotificaciones(ultimas, new Date())
                .map(n => ({ ...n, extra: { ...n.extra, firma: firma(n) } }));
            const pendientes = (await plugin().getPending()).notifications || [];
            const porId = new Map(pendientes.map(p => [p.id, p]));
            const idsDeseados = new Set(deseadas.map(d => d.id));
            const activas = new Set(ultimas.filter(a => a.activa).map(a => a.id));

            // Sobran: las que ya no corresponden. Las pospuestas se respetan mientras su alarma siga activa.
            const sobran = pendientes.filter(p => slotDeId(p.id) === SLOT_POSPUESTA
                ? !activas.has(alarmaDeId(p.id)) : !idsDeseados.has(p.id));
            // Faltan o cambiaron: las que no están programadas o tienen otra huella.
            const faltan = deseadas.filter(d => {
                const p = porId.get(d.id);
                return !p || !p.extra || p.extra.firma !== d.extra.firma;
            });
            const cambiadas = faltan.filter(d => porId.has(d.id));

            const aCancelar = [...sobran, ...cambiadas].map(n => ({ id: n.id }));
            if (aCancelar.length) await plugin().cancel({ notifications: aCancelar });
            if (faltan.length) await plugin().schedule({ notifications: faltan });
        }
        await actualizarAviso();
    }

    // Las sincronizaciones se ponen en cola para que nunca se solapen
    let cola = Promise.resolve();
    function sincronizar(alarmas) {
        ultimas = Array.isArray(alarmas) ? alarmas : [];
        if (!esNativo()) return Promise.resolve();
        cola = cola.then(sincronizarAhora).catch((error) => { registrar('sincronizar las alarmas', error); });
        return cola;
    }

    // ===================================================================
    // TOCAR LA NOTIFICACIÓN Y SUS BOTONES (tarea 5.3)
    // ===================================================================
    async function pedirJSON(url, opciones = {}) {
        const controller = new AbortController();
        const t = setTimeout(() => controller.abort(), TIMEOUT_MS);
        try {
            const r = await fetch(url, { ...opciones, signal: controller.signal });
            const datos = await r.json().catch(() => ({}));
            if (!r.ok) throw new Error(datos.error || 'HTTP ' + r.status);
            return datos;
        } finally {
            clearTimeout(t);
        }
    }

    const esperar = (ms) => new Promise(r => setTimeout(r, ms));

    // Al arrancar la app desde una notificación, conexion.js aún está cargando las alarmas: se espera un poco
    async function esperarAlarmasCargadas() {
        for (let i = 0; i < 25; i++) {
            if (puente() && puente().cargadas()) return true;
            await esperar(200);
        }
        return false;
    }

    // Quita de la bandeja la notificación de esa alarma y cancela su recordatorio pospuesto
    async function limpiarNotificacionesDe(alarmaId) {
        const ids = [];
        for (let slot = 0; slot <= SLOT_POSPUESTA; slot++) ids.push(idNotificacion(alarmaId, slot));
        const entregadas = ((await plugin().getDeliveredNotifications()).notifications || []).filter(n => ids.includes(n.id));
        if (entregadas.length) await plugin().removeDeliveredNotifications({ notifications: entregadas });
        await plugin().cancel({ notifications: [{ id: idNotificacion(alarmaId, SLOT_POSPUESTA) }] });
    }

    // «Ya lo hice» sin abrir el aviso: registra que sonó y confirma la toma (mismos endpoints que conexion.js)
    async function confirmarDesdeNotificacion(extra) {
        const ahora = new Date();
        const todas = await pedirJSON('/api/mis-alarmas?todas=1');
        const alarma = todas.find(a => a.id === extra.alarmaId);
        const cabeceras = { 'Content-Type': 'application/json' };

        if (alarma && alarma.activa && alarma.fecha && momentoDe(alarma.fecha, alarma.hora) <= ahora) {
            // La alarma está "vencida" y nadie la ha registrado: se registra y se confirma
            const sonada = await pedirJSON('/api/alarmas/' + alarma.id + '/sonada', {
                method: 'POST', headers: cabeceras,
                body: JSON.stringify({ fecha_local: fechaISO(ahora), hora_local: horaHHMM(ahora), fecha_prevista: alarma.fecha })
            });
            await pedirJSON('/api/tomas/' + sonada.registro_id + '/confirmar', { method: 'POST' });
            return 1;
        }
        // Ya se registró (por ejemplo, la app estaba abierta): se confirman sus tomas pendientes
        let confirmadas = 0;
        const pendientes = await pedirJSON('/api/mis-tomas-pendientes');
        for (const t of pendientes) {
            if (t.titulo === extra.titulo && (t.dosis || '') === (extra.dosis || '')) {
                await pedirJSON('/api/tomas/' + t.toma_id + '/confirmar', { method: 'POST' });
                confirmadas++;
            }
        }
        return confirmadas;
    }

    // «Posponer 10 min»: una notificación nueva y única dentro de 10 minutos
    async function posponerDesdeNotificacion(extra) {
        const cuando = new Date(Date.now() + POSPONER_MIN * 60000);
        await plugin().schedule({ notifications: [{
            id: idNotificacion(extra.alarmaId, SLOT_POSPUESTA),
            title: extra.titulo,
            body: 'Recordatorio pospuesto' + (extra.dosis ? ' · Dosis: ' + extra.dosis : ''),
            channelId: CANAL_ID, actionTypeId: TIPO_ACCIONES,
            schedule: { at: cuando, allowWhileIdle: true },
            extra: { ...extra, pospuesta: true }
        }] });
        return cuando;
    }

    async function alAccion(evento) {
        const extra = (evento.notification && evento.notification.extra) || {};
        if (!extra.alarmaId) return;                    // no es una de nuestras notificaciones
        // Tocar la notificación solo abre la app: conexion.js enseña el aviso con sus botones y registra la toma
        if (evento.actionId !== ACCION_HECHO && evento.actionId !== ACCION_POSPONER) return;
        try {
            if (evento.actionId === ACCION_HECHO) {
                await confirmarDesdeNotificacion(extra);
            } else {
                await posponerDesdeNotificacion(extra);
                await esperarAlarmasCargadas();
                if (puente()) puente().marcarGestionada(extra.alarmaId);   // que el aviso web no salte ahora
            }
            if (evento.notification.id !== undefined) {
                await plugin().removeDeliveredNotifications({ notifications: [{ id: evento.notification.id }] });
            }
            if (evento.actionId === ACCION_HECHO) await limpiarNotificacionesDe(extra.alarmaId);
            if (puente()) {
                puente().cerrarAviso(extra.titulo, extra.dosis);
                await puente().recargar();
            }
        } catch (error) {
            registrar('gestionar la notificación', error);
        }
    }

    // La notificación llegó con la app abierta
    async function alRecibir(notificacion) {
        const extra = notificacion.extra || {};
        if (!extra.alarmaId) return;
        try {
            if (extra.pospuesta) {
                // Una pospuesta no tiene aviso web esperándola: se le pide a conexion.js que vuelva a enseñarlo.
                // La notificación se DEJA en la bandeja: si la web no puede enseñar el aviso, queda como respaldo.
                if (puente()) puente().reabrir(extra.alarmaId);
                return;
            }
            // Una normal: el aviso ya lo enseña conexion.js, así que se limpia la bandeja
            await plugin().removeDeliveredNotifications({ notifications: [{ id: notificacion.id }] });
        } catch (error) {
            registrar('gestionar la notificación recibida', error);
        }
    }

    // ===================================================================
    // LLAMADAS QUE HACE conexion.js
    // ===================================================================
    // Al crear una alarma: es el momento con contexto para pedir el permiso de notificaciones
    async function alCrearAlarma() {
        if (!esNativo()) return;
        await solicitarPermisos();
    }

    // Al confirmar un aviso en pantalla: se retira la notificación y se cancela el recordatorio pospuesto
    async function alConfirmar(aviso) {
        if (!esNativo() || !puente()) return;
        try {
            await listo;
            const alarma = puente().buscar(aviso.titulo, aviso.dosis);
            if (alarma) await limpiarNotificacionesDe(alarma.id);
        } catch (error) {
            registrar('limpiar tras confirmar', error);
        }
    }

    // ===================================================================
    // ARRANQUE
    // ===================================================================
    let iniciado = false;
    function iniciar() {
        if (iniciado || !esNativo()) return listo;
        iniciado = true;
        listo = (async () => {
            try {
                await prepararCanal();
                await plugin().registerActionTypes({ types: [{ id: TIPO_ACCIONES, actions: [
                    { id: ACCION_HECHO, title: 'Ya lo hice' },
                    { id: ACCION_POSPONER, title: 'Posponer ' + POSPONER_MIN + ' min' }
                ] }] });
                plugin().addListener('localNotificationReceived', alRecibir);
                plugin().addListener('localNotificationActionPerformed', alAccion);
                // Al volver a la app (por ejemplo, de los ajustes del móvil) se vuelven a comprobar los permisos
                document.addEventListener('visibilitychange', () => { if (!document.hidden) sincronizar(ultimas); });
                API.activo = true;
            } catch (error) {
                registrar('preparar las notificaciones', error);
            }
        })();
        return listo;
    }

    const API = {
        activo: false,
        // Si en el móvil suenan DOS veces (notificación y sonido web), pon esto a true: conexion.js
        // dejará de reproducir su sonido dentro de la app y sonará solo la notificación.
        silenciarSonidoWeb: false,
        sincronizar, alCrearAlarma, alConfirmar, iniciar,
        puras: { construirNotificaciones, firma, diaCapacitor, idNotificacion, alarmaDeId, slotDeId },
        _alAccion: alAccion, _alRecibir: alRecibir
    };
    window.AlarmasNativas = API;
    window.AlarmasNativas.silenciarSonidoWeb = true;
    if (esNativo()) iniciar();
})();