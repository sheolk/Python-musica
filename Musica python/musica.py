import numpy as np
import pyaudio

# Diccionario de notas musicales con sus frecuencias en Hz
NOTAS = {
    'DO4': 261.63,
    'RE4': 293.66,
    'MI4': 329.63,
    'FA4': 349.23,
    'SOL4': 392.00,
    'LA4': 440.00,
    'SI4': 493.88,
    'DO5': 523.25,
    'SILENCIO': 0
}

# Tasa de muestreo estándar para audio (44.1 kHz)
SAMPLE_RATE = 44100


def generar_onda(frecuencia: float, duracion_seg: float, volumen: float = 0.4) -> np.ndarray:
    """
    Genera una onda senoidal con envelope suave para evitar clicks.
    
    Matemática de ondas senoidales:
    - Una onda senoidal se define como y(t) = A * sin(2πft)
    - Donde A es la amplitud (volumen), f es la frecuencia en Hz, y t es el tiempo
    - 2πf es la frecuencia angular (omega), que determina qué tan rápido oscila la onda
    - La función sin() genera valores entre -1 y 1, representando el ciclo completo de la onda
    - El envelope suave (fade in/out) evita discontinuidades bruscas que causan clicks audibles
    
    Args:
        frecuencia: Frecuencia de la nota en Hz (0 para silencio)
        duracion_seg: Duración de la nota en segundos
        volumen: Amplitud de la onda (0.0 a 1.0)
    
    Returns:
        Array numpy con la onda generada en formato float32
    """
    num_muestras = int(SAMPLE_RATE * duracion_seg)
    
    # Si frecuencia es 0, retornar silencio (array de ceros)
    if frecuencia == 0:
        return np.zeros(num_muestras, dtype=np.float32)
    
    # Generar vector de tiempo
    # np.linspace crea num_muestras puntos equidistantes entre 0 y duracion_seg
    # endpoint=False excluye el punto final para evitar discontinuidad en el loop
    t = np.linspace(0, duracion_seg, num_muestras, endpoint=False)
    
    # Generar onda senoidal pura
    # sin(2πft) genera un ciclo completo cada 1/f segundos
    onda = np.sin(2 * np.pi * frecuencia * t)
    
    # Aplicar envelope suave (fade in/out) para evitar clicks
    # Esto hace que la onda comience y termine suavemente en amplitud 0
    fade_samples = int(SAMPLE_RATE * 0.01)  # 10ms de fade
    
    # Fade in: multiplicar primeros samples por valores de 0 a 1
    onda[:fade_samples] *= np.linspace(0, 1, fade_samples)
    
    # Fade out: multiplicar últimos samples por valores de 1 a 0
    onda[-fade_samples:] *= np.linspace(1, 0, fade_samples)
    
    # Aplicar volumen y convertir a float32
    return (onda * volumen).astype(np.float32)


def reproducir_melodia(melodia: list[tuple[int, float]]):
    """
    Reproduce una melodía usando PyAudio.
    
    Args:
        melodia: Lista de tuplas (frecuencia_hz, duracion_seg)
    """
    # Inicializar PyAudio
    p = pyaudio.PyAudio()
    
    try:
        # Abrir stream de audio
        # format=paFloat32: usamos floats de 32 bits para mayor precisión
        # channels=1: audio mono (un canal)
        # rate=SAMPLE_RATE: tasa de muestreo de 44.1 kHz
        stream = p.open(format=pyaudio.paFloat32,
                       channels=1,
                       rate=SAMPLE_RATE,
                       output=True)
        
        try:
            # Reproducir cada nota de la melodía
            for frecuencia, duracion in melodia:
                # Generar la onda para esta nota
                onda = generar_onda(frecuencia, duracion)
                
                # Escribir los bytes al stream de audio
                # tobytes() convierte el array numpy a bytes que PyAudio puede reproducir
                stream.write(onda.tobytes())
        
        finally:
            # Cerrar el stream para liberar recursos
            stream.close()
    
    finally:
        # Cerrar PyAudio para liberar recursos
        p.terminate()


# Definición de melodías
ESCALA_ASCENDENTE = [
    (NOTAS['DO4'], 0.3),
    (NOTAS['RE4'], 0.3),
    (NOTAS['MI4'], 0.3),
    (NOTAS['FA4'], 0.3),
    (NOTAS['SOL4'], 0.3),
    (NOTAS['LA4'], 0.3),
    (NOTAS['SI4'], 0.3),
    (NOTAS['DO5'], 0.3),
]

CUMPLEANOS = [
    (NOTAS['DO4'], 0.3),
    (NOTAS['DO4'], 0.3),
    (NOTAS['RE4'], 0.3),
    (NOTAS['DO4'], 0.3),
    (NOTAS['FA4'], 0.3),
    (NOTAS['MI4'], 0.3),
    (NOTAS['DO4'], 0.3),
]

ESCALA_DESCENDENTE = [
    (NOTAS['DO5'], 0.3),
    (NOTAS['SI4'], 0.3),
    (NOTAS['LA4'], 0.3),
    (NOTAS['SOL4'], 0.3),
    (NOTAS['FA4'], 0.3),
    (NOTAS['MI4'], 0.3),
    (NOTAS['RE4'], 0.3),
    (NOTAS['DO4'], 0.3),
]


if __name__ == '__main__':
    print("=== Generador de Melodías Matemáticas ===")
    print("Selecciona una melodía:")
    print("1. Escala Ascendente (DO4 a DO5)")
    print("2. Cumpleaños (primeras 7 notas)")
    print("3. Escala Descendente (DO5 a DO4)")
    
    try:
        opcion = input("\nIngresa el número (1-3): ")
        
        melodias = {
            '1': ('Escala Ascendente', ESCALA_ASCENDENTE),
            '2': ('Cumpleaños', CUMPLEANOS),
            '3': ('Escala Descendente', ESCALA_DESCENDENTE)
        }
        
        if opcion in melodias:
            nombre, melodia = melodias[opcion]
            print(f"\nReproduciendo: {nombre}")
            print("Presiona Ctrl+C para detener...")
            reproducir_melodia(melodia)
            print("\n¡Reproducción completada!")
        else:
            print("\nOpción no válida.")
    
    except KeyboardInterrupt:
        print("\n\nReproducción interrumpida por el usuario.")
    except Exception as e:
        print(f"\nError: {e}")
