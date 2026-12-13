# TL-WR840N (ES) V6.20: resultado de la revisión header-only

## Conclusión

El artefacto OpenWrt existente no puede transformarse de forma segura en una imagen aceptable por el panel OEM mediante un cambio únicamente del encabezado. El error 4503 no se debe al nombre del archivo ni a un único valor `HWREVADD`.

No se debe volver a cargar el Release `wr840n-es-v6.20-factory-hwrevadd6` en el panel. Ese archivo es un candidato experimental rechazado por el router y queda documentado solo para trazabilidad.

## Comparación reproducida

Se compararon:

- Firmware OEM oficial: `TL-WR840Nv6_EU_0.9.1_4.19_up_boot[231120-rel85982].bin`, incluido en `TL-WR840N(EU)_V6.20_231120.zip` descargado desde TP-Link.
- Artefacto OpenWrt del workflow `49163049002` y su parche `HWREVADD=0x6`.

| Campo | OEM V6.20 | OpenWrt existente |
|---|---:|---:|
| Tamaño del archivo | `0x3e0200` (4,063,744) | `0x3d0000` (3,997,696) |
| Header version | 3 | 3 |
| HWID | `0x08400006` | `0x08400006` |
| HWREV | `0x1` | `0x1` |
| HWREVADD | `0x7` | `0x7` en el original; `0x6` en el parche publicado |
| Kernel offset | `0x10400` | `0x200` |
| Kernel length | `0xee42c` | `0x1292cd` |
| Rootfs offset | `0xf0000` | `0x1294d0` |
| Rootfs length | `0x2de000` | `0x209692` |
| Boot length | `0xfffc` | `0` |
| Firmware length del header | `0x3e0200` | `0x3d0000` |

El firmware oficial confirma que `HWREVADD=0x7` es el valor de esta variante EU V6.20; cambiarlo a `0x6` fue incorrecto. Sin embargo, restaurar `0x7` tampoco resuelve el problema porque el layout y los tamaños de las regiones siguen siendo incompatibles.

## Por qué no basta con editar el header

El panel OEM valida una imagen que corresponde a su layout de actualización. El binario OpenWrt actual contiene el kernel en otra posición, un kernel de tamaño distinto, el rootfs en otra posición y no contiene el bloque de bootloader que declara la imagen oficial `up_boot`. Cambiar `HWREVADD`, `fw_length` o los offsets no mueve ni reconstruye esos datos; produciría un archivo internamente inconsistente y no es una reparación segura.

Por esa razón se detiene el workflow de parche rápido y no se publica otro BIN como “instalable desde GUI”. El método documentado y técnicamente apropiado para este dispositivo es TFTP/recovery, usando una imagen preparada para ese método. La instalación desde el panel no queda demostrada para este artefacto.

## Fuentes y trazabilidad

- Firmware OEM oficial: `https://static.tp-link.com/upload/firmware/2024/202404/20240428/TL-WR840N%28EU%29_V6.20_231120.zip`
- Página técnica del dispositivo: `https://openwrt.org/toh/hwdata/tp-link/tp-link_tl-wr840n_v6`
- Release experimental rechazado: `https://github.com/vjnzbcsbgf-maker/OpenWrt-Lite/releases/tag/wr840n-es-v6.20-factory-hwrevadd6`
- Run fuente del artefacto: `49163049002`
- Run del parche header-only: `49174304413`
