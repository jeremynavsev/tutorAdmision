"use client";

import { useLayoutEffect, useRef, useState } from "react";
import type { Mensaje } from "@/lib/chats";
import { IconoAlerta, IconoReintentar } from "./Iconos";

type Props = {
  mensajes: Mensaje[];
  pensando: boolean;
  /** Ids de mensajes del tutor que deben aparecer palabra por palabra. */
  animar: Set<string>;
  /** Fotos de esta sesión (no se guardan en el historial). */
  fotos: Record<string, string>;
  /** Id del mensaje del estudiante al que el tutor no pudo responder, si hay. */
  sinRespuestaId: string | null;
  onReintentar: () => void;
};

/** Conversación: el tutor sin burbuja con la etiqueta "MAEstro"; el estudiante en burbuja a la derecha. */
export default function Conversacion({ mensajes, pensando, animar, fotos, sinRespuestaId, onReintentar }: Props) {
  const panel = useRef<HTMLDivElement>(null);
  const lista = useRef<HTMLOListElement>(null);
  const seguirFinal = useRef(true);
  const ultimoScrollAutomatico = useRef<number | null>(null);

  useLayoutEffect(() => {
    const vista = panel.current;
    const contenido = lista.current;
    if (!vista || !contenido) return;

    const mostrarFinal = () => {
      if (!seguirFinal.current) return;
      vista.scrollTop = vista.scrollHeight;
      ultimoScrollAutomatico.current = vista.scrollTop;
    };

    mostrarFinal();
    // Las fotos, la pizarra y el redactor pueden cambiar el tamaño sin agregar mensajes.
    const cambios = new ResizeObserver(mostrarFinal);
    cambios.observe(vista);
    cambios.observe(contenido);
    return () => cambios.disconnect();
  }, [mensajes.length, pensando, sinRespuestaId]);

  return (
    <div
      ref={panel}
      className="conversacion-scroll"
      role="region"
      aria-label="Conversación con MAEstro"
      tabIndex={0}
      onScroll={({ currentTarget: vista }) => {
        // La pizarra puede cambiar de tamaño entre un ajuste automático y su evento de scroll.
        if (vista.scrollTop === ultimoScrollAutomatico.current) return;
        ultimoScrollAutomatico.current = null;
        // scrollTop puede tener decimales mientras las alturas se redondean a píxeles enteros.
        const alFinal = vista.scrollHeight - vista.clientHeight - vista.scrollTop <= 2;
        if (alFinal === seguirFinal.current) return;
        seguirFinal.current = alFinal;
        // Al apartarse del final, el navegador conserva el mensaje que se está leyendo.
        vista.style.overflowAnchor = alFinal ? "none" : "auto";
      }}
    >
      <ol ref={lista} className="conversacion" aria-live="polite">
        {mensajes.map((m) =>
          m.autor === "tutor" ? (
            <li key={m.id} className="mensaje mensaje-tutor">
              <p className="autor">
                MAEstro
                {m.pista && <SelloPista animar={animar.has(m.id)} />}
              </p>
              <TextoTutor texto={m.texto} animar={animar.has(m.id)} />
            </li>
          ) : (
            <li key={m.id} className="mensaje mensaje-estudiante">
              <span className="solo-lectores">Vos: </span>
              {m.foto &&
                (fotos[m.id] ? (
                  <FotoEnviada src={fotos[m.id]} />
                ) : (
                  <p className="foto-ausente">Foto enviada (las fotos no se guardan en el historial)</p>
                ))}
              {m.texto && <p>{m.texto}</p>}
            </li>
          ),
        )}
        {sinRespuestaId && !pensando && mensajes.some((m) => m.id === sinRespuestaId) && (
          <li className="mensaje sin-respuesta">
            <IconoAlerta />
            <span>No llegó la respuesta.</span>
            <button type="button" className="boton-reintentar" onClick={onReintentar}>
              <IconoReintentar />
              Reintentar
            </button>
          </li>
        )}
        {pensando && (
          <li className="mensaje mensaje-tutor">
            <p className="autor">MAEstro</p>
            <p className="pensando" role="status">
              Generando respuesta…
              <span className="pensando-puntos" aria-hidden="true">
                <span />
                <span />
                <span />
              </span>
            </p>
          </li>
        )}
      </ol>
    </div>
  );
}

/** La foto que mandó el estudiante; mientras el navegador la carga se ve un bloque con brillo. */
function FotoEnviada({ src }: { src: string }) {
  const [cargada, setCargada] = useState(false);
  return (
    <>
      {!cargada && <div className="cargando-foto" role="status" aria-label="Cargando la foto" />}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={src}
        alt="Foto que enviaste"
        hidden={!cargada}
        onLoad={() => setCargada(true)}
      />
    </>
  );
}

/** Etiqueta "pista" escrita con tiza y subrayada a mano. No muestra cuántas pistas van:
 *  ese conteo solo lo usa el tutor para dosificar la ayuda. */
function SelloPista({ animar }: { animar: boolean }) {
  return (
    <span className="sello-pista">
      pista
      <svg viewBox="0 0 40 6" preserveAspectRatio="none" aria-hidden="true">
        <path d="M1 4 C 10 2, 22 5.5, 39 2.5" pathLength={1} className={animar ? "trazo-animado" : undefined} />
      </svg>
    </span>
  );
}

/** Todas las palabras ocupan su espacio desde el inicio; la animación solo cambia la opacidad. */
function TextoTutor({ texto, animar }: { texto: string; animar: boolean }) {
  if (!animar) return <p>{texto}</p>;

  const palabras = texto.match(/\S+\s*|\s+/g) ?? [];
  // Las respuestas largas también terminan de aparecer en menos de un segundo.
  const intervalo = Math.min(45, 750 / Math.max(1, palabras.length - 1));

  return (
    <p>
      <span className="solo-lectores">{texto}</span>
      <span aria-hidden="true">
        {palabras.map((palabra, i) => (
          <span key={i} className="palabra" style={{ animationDelay: `${i * intervalo}ms` }}>
            {palabra}
          </span>
        ))}
      </span>
    </p>
  );
}
