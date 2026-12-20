#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 VIKINGYFY
set -euo pipefail

# 可选环境变量：默认锁定 Linux 6.18.68
TARGET_KVER="${WRT_KVER_618:-.68}"

# 移除 luci-app-attendedsysupgrade
find ./feeds/luci/collections/ -type f -name "Makefile" -exec sed -i "/attendedsysupgrade/d" {} +

# 修改默认主题
find ./feeds/luci/collections/ -type f -name "Makefile" -exec sed -i "s/luci-theme-bootstrap/luci-theme-${WRT_THEME}/g" {} +

# 修改 immortalwrt.lan 关联 IP（保持与 QCB-ALL.yml 的 192.168.10.1 一致）
find ./feeds/luci/modules/luci-mod-system/ -type f -name "flash.js" -exec sed -i "s/192\.168\.[0-9]*\.[0-9]*/${WRT_IP}/g" {} +

# 添加编译日期标识
find ./feeds/luci/modules/luci-mod-status/ -type f -name "10_system.js" -exec sed -i "s/(\(luciversion || ''\))/(\1) + (' \/ ${WRT_MARK}-${WRT_DATE}')/g" {} +

# 修改默认 WIFI 账号密码
WIFI_UC="./package/network/config/wifi-scripts/files/lib/wifi/mac80211.uc"
ROUTER_TOOL="./package/emortal/luci-app-router-tool/root/etc/config/router-tool"
for file in "$ROUTER_TOOL" "$WIFI_UC"; do
	[ -f "$file" ] && sed -i "s/ssid '.*'/ssid '${WRT_SSID}'/g; s/key '.*'/key '${WRT_WORD}'/g" "$file"
done

# 修改默认 IP 地址与主机名
CFG_FILE="./package/base-files/files/bin/config_generate"
if [ -f "$CFG_FILE" ]; then
	sed -i "s/192\.168\.[0-9]*\.[0-9]*/${WRT_IP}/g" "$CFG_FILE"
	sed -i "s/hostname='.*'/hostname='${WRT_NAME}'/g" "$CFG_FILE"
fi

# 配置文件修改
{
	echo "CONFIG_PACKAGE_luci=y"
	echo "CONFIG_LUCI_LANG_zh_Hans=y"
	echo "CONFIG_PACKAGE_luci-theme-${WRT_THEME}=y"
	echo "CONFIG_PACKAGE_luci-app-${WRT_THEME}=y"
	echo "CONFIG_PACKAGE_luci-app-${WRT_THEME}-config=y"
} >> ./.config

# 引入私有扩展配置
if [ -f "${GITHUB_WORKSPACE:-}/Config/PRIVATE.txt" ]; then
	echo "Applying private configurations from PRIVATE.txt..."
	cat "${GITHUB_WORKSPACE}/Config/PRIVATE.txt" >> ./.config
fi

# 手动调整的插件
if [ -n "${WRT_PACKAGE:-}" ]; then
	echo -e "$WRT_PACKAGE" >> ./.config
fi

# 高通平台调整（兼容旧 qualcommax nowifi 配置）
DTS_PATH="./target/linux/qualcommax/dts/"
if [[ "${WRT_TARGET^^}" == *"QUALCOMMAX"* ]] && [[ "${WRT_WIFI:-}" == "WIFI-NO" ]]; then
	find "$DTS_PATH" -type f ! -iname '*nowifi*' -exec sed -i 's/ipq\(6018\|8074\).dtsi/ipq\1-nowifi.dtsi/g' {} +
	echo "qualcommax set up nowifi successfully!"
fi

# 锁定 Linux 6.18.68 版本、同步官方真实 SHA256 哈希
K618_MK="./target/linux/generic/kernel-6.18"
if [ ! -f "$K618_MK" ]; then
	echo "ERROR: ${K618_MK} not found, cannot lock Linux 6.18${TARGET_KVER}" >&2
	exit 1
fi

sed -i -E "s|^(LINUX_VERSION-6\.18[[:space:]]*=[[:space:]]*).*|\1${TARGET_KVER}|" "$K618_MK"

TARBALL="linux-6.18${TARGET_KVER}.tar.xz"
SHA_URL="https://cdn.kernel.org/pub/linux/kernel/v6.x/sha256sums.asc"
REAL_HASH="$(curl -fsSL "$SHA_URL" | awk -v f="$TARBALL" '$2 == f {print $1; exit}')"

if [ -z "$REAL_HASH" ]; then
	echo "ERROR: failed to fetch SHA256 for ${TARBALL} from ${SHA_URL}" >&2
	exit 1
fi

if grep -qE "^LINUX_KERNEL_HASH-6\.18${TARGET_KVER}[[:space:]]*=" "$K618_MK"; then
	sed -i -E "s|^(LINUX_KERNEL_HASH-6\.18${TARGET_KVER}[[:space:]]*=[[:space:]]*).*|\1${REAL_HASH}|" "$K618_MK"
else
	printf '\nLINUX_KERNEL_HASH-6.18%s = %s\n' "$TARGET_KVER" "$REAL_HASH" >> "$K618_MK"
fi

echo "Locked ${TARBALL} -> SHA256: ${REAL_HASH}"

# 同步修改三频 MLO 默认密码
MLO_SCRIPT="./files/etc/uci-defaults/99-sbe1v1k-wifi-mlo"
[ -f "$MLO_SCRIPT" ] && sed -i "s/key='12345678'/key='zx6659675'/g" "$MLO_SCRIPT"

# 移除 Linux 6.18 上游已合入的冲突补丁
rm -f ./target/linux/generic/pending-6.18/791-tg3-Fix-DMA-allocations-on-57766-devices.patch
