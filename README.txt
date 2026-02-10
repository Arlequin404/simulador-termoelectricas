PROYECTO ECUADOR (WEB): HIDRO + TÉRMICAS CON PROGRAMACIÓN DINÁMICA (DP)
------------------------------------------------------------------------
Interfaz web (HTML/CSS) usando Flask.

Qué hace:
- Demanda por zonas (Costa, Sierra, Oriente) (datos demostrativos).
- Hidro por plantas: Paute/Sopladora, Agoyán, San Francisco, Coca Codo (datos demostrativos).
- Contingencias: seleccionar 1 o más hidroeléctricas fuera de servicio, con hora inicio y duración.
- Para cada hora (24h), calcula el déficit y decide el despacho térmico óptimo con Programación Dinámica tipo Mochila.

Cómo ejecutar:
1) Instalar dependencias:
   pip install -r requirements.txt
2) Ejecutar:
   python app.py
3) Abrir en navegador:
   http://127.0.0.1:5000

Notas:
- La interacción es en el navegador (HTML/CSS), no con consola.
- Los datos son demostrativos (puedes ajustar con históricos).
