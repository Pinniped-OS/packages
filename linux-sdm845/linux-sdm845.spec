%global soc sdm845
%global kernel_version 7.3.0
%global tree_url https://cdn.kernel.org/pub/linux/kernel/v7.x
%global tree_tag 7.3
%global tree_source %{tree_url}/linux-%{tree_tag}.tar.xz
%global tree_dir linux-%{tree_tag}
%global tree_sha256 87363c24f10e06321eb362765521094e94471f6bff8bce2d6b3e40f39f004953
%global ark_config_url https://src.fedoraproject.org/rpms/kernel/raw/dd506226d7aa65f6ed5251f17c6e93e7d4c4a126/f/kernel-aarch64-fedora.config
%global ark_sha256 d9a19b8a0f90c2cea1aad35583f9ccbdadc3f1a83f04c04a47f6c0b798038bca
# Generated from kernel-soc.defines and .github/kernel/kernel-soc.spec.in.
# Regenerate the package spec after changing either input.
Name:           linux-%{soc}
Version:        %{kernel_version}
Release:        1%{?dist}
Summary:        Linux kernel for %{soc} devices
License:        GPL-2.0-only
URL:            %{tree_url}
Source0:        %{tree_source}
Source1:        %{ark_config_url}
Source2:        %{soc}.config
Source3:        configure-soc-kernel.sh
Source4:        kconfig-check.py
Source5:        pmaports.toml
Source6:        bootc.toml
Source7:        LICENSE.pmaports
Source8:        %{soc}.toml

ExclusiveArch:  aarch64
BuildRequires:  bc, bison, flex, gcc, gcc-aarch64-linux-gnu, make
BuildRequires:  elfutils-libelf-devel, kmod, openssl-devel, perl, python3 >= 3.11, xz

%description
Linux kernel for %{soc} devices based on the Fedora ARK configuration.

%prep
echo "%{tree_sha256}  %{SOURCE0}" | sha256sum -c
echo "%{ark_sha256}  %{SOURCE1}" | sha256sum -c
%setup -q -n %{tree_dir}

%build
bash %{SOURCE3} %{SOURCE1} %{SOURCE2} %{SOURCE4} %{SOURCE5} %{SOURCE6} %{kernel_version} %{SOURCE8}
%if ! 0%{?config_check_only}
make %{?_smp_mflags} ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- \
    LOCALVERSION=-%{release}.%{_target_cpu}+%{soc} vmlinuz.efi modules dtbs
%endif

%install
%if ! 0%{?config_check_only}
kver=$(make -s ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- \
    LOCALVERSION=-%{release}.%{_target_cpu}+%{soc} kernelrelease)
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- \
    LOCALVERSION=-%{release}.%{_target_cpu}+%{soc} \
    INSTALL_MOD_PATH=%{buildroot}%{_prefix} modules_install
rm -f %{buildroot}%{_prefix}/lib/modules/$kver/build
install -Dm0644 arch/arm64/boot/vmlinuz.efi \
    %{buildroot}%{_prefix}/lib/modules/$kver/vmlinuz
install -d %{buildroot}%{_prefix}/lib/modules/$kver/dtbs/qcom
install -m0644 arch/arm64/boot/dts/qcom/%{soc}-*.dtb \
    %{buildroot}%{_prefix}/lib/modules/$kver/dtbs/qcom/
%endif

%files
%license COPYING
%{_prefix}/lib/modules/*

%changelog
* Sat Dec 05 2026 Pinniped OS <noreply@pinniped-os.invalid> - 7.3.0-1
- Add SoC kernel based on Fedora ARK configuration
