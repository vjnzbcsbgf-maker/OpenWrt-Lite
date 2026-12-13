# Auditoría de compatibilidad: TP-Link TL-WR840N V6.20

**Veredicto: no se puede certificar como 100% compatible con la información disponible. El firmware debe permanecer como candidato y no como imagen aprobada para flasheo.**

El perfil de hardware general coincide con el TL-WR840N v6: MediaTek MT7628N, 4 MB de flash, 32 MB de RAM, subtarget `ramips/mt76x8` y arquitectura `mipsel_24kc`. OpenWrt marca este dispositivo como EOL y advierte que los equipos 4/32 no tienen recursos suficientes para una versión actual y segura. [1]

El fork que utiliza el workflow no es un perfil oficial actual de OpenWrt. Su README documenta un port comunitario basado en OpenWrt 19.07 para `TL-WR840N v6`, `v6.1` y `v6.2`. También indica que el archivo `sysupgrade` debe quedar por debajo de 3.5 MiB para conservar espacio JFFS2. La documentación no demuestra compatibilidad con una variante regional `ES` ni con cada unidad comercial `V6.20`. [2]

La página oficial de TP-Link consultada publica firmware para `TL-WR840N(EU)_V6.20` y exige verificar la versión de hardware y usar el sitio regional del lugar de compra. TP-Link advierte que instalar firmware incorrecto puede dañar el equipo y anular la garantía. [3]

Un hilo del foro de OpenWrt registra que un equipo anunciado como V6.20 rechazó una imagen destinada a otra revisión. La respuesta técnica recomienda no usar firmware de otro modelo o revisión sin confirmar el layout de flash y el hardware. [4]

## Estado del workflow de OpenWrt-Lite

El workflow actual:

- compila un fork legado fijado a OpenWrt 19.07;
- selecciona el perfil `tl-wr840n-v6.2`;
- añade PPPoE;
- comprueba que los artefactos se llamen `factory.bin` y `sysupgrade.bin`;
- limita el `sysupgrade` a 3.5 MiB;
- publica el resultado solo como artefacto candidato de GitHub Actions, no como Release aprobado.

Una compilación exitosa comprobaría que el toolchain genera un archivo. No comprobaría el HWID aceptado por el firmware TP-Link, el mapa de particiones de la unidad, la ubicación de la calibración Wi-Fi ni el arranque físico del router.

## Datos necesarios para una certificación de la unidad

Antes de habilitar una imagen para flasheo desde el panel se necesitan estos datos de la unidad física:

1. Fotografía nítida de la etiqueta inferior, incluyendo el texto completo del modelo y la región: `EU`, `ES` u otra.
2. Versión de hardware y versión de firmware mostradas por el panel original.
3. Nombre exacto y checksum del firmware oficial instalado.
4. Identificación de la placa, chip flash y particiones, obtenida mediante consola serial o un volcado de respaldo autorizado.
5. Confirmación de que el archivo de fábrica contiene el encabezado TP-Link/HWID esperado por esa región.
6. Prueba en una unidad física idéntica, con método de recuperación documentado y restauración del firmware original comprobada.

Hasta reunir esos datos, no se debe subir el archivo `factory.bin` desde el panel. El archivo `sysupgrade.bin` tampoco debe usarse desde el firmware original; está destinado a un sistema OpenWrt ya instalado y con el mismo perfil.

## Conclusión operativa

El repositorio puede producir una **candidata comunitaria para el perfil v6.2**, pero no una imagen certificada como 100% compatible con cualquier TL-WR840N V6.20. Para certificar tu router concreto hay que identificar primero su región y comparar su HWID, particiones y calibración con el perfil del fork.

## Referencias

[1]: https://openwrt.org/toh/hwdata/tp-link/tp-link_tl-wr840n_v6 "OpenWrt Techdata: TP-Link TL-WR840N v6"
[2]: https://github.com/IcedShake/openwrt-19.07-tl-wr840n-v6.x "IcedShake OpenWrt 19.07 TL-WR840N v6.x"
[3]: https://www.tp-link.com/uy/support/download/tl-wr840n/ "TP-Link: descargas del TL-WR840N V6.20"
[4]: https://forum.openwrt.org/t/tl-wr840n-v6-20-openwrt-support/31629 "OpenWrt Forum: TL-WR840N v6.20 OpenWrt Support"
