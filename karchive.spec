%define major 5
%define libname %mklibname KF5Archive %{major}
%define devname %mklibname KF5Archive -d
%define stable %([ "`echo %{version} |cut -d. -f3`" -ge 80 ] && echo -n un; echo -n stable)

Name:		karchive
Version:	5.116.0
Release:	2
Source0:	http://download.kde.org/%{stable}/frameworks/%(echo %{version} |cut -d. -f1-2)/%{name}-%{version}.tar.xz
Summary:	The KDE Frameworks 5 archiving library
URL:		https://kde.org/
License: 	LGPL
Group:		System/Libraries
BuildRequires:	cmake(ECM)
BuildRequires:	extra-cmake-modules-plasma5
BuildRequires:	cmake(Qt5LinguistTools)
BuildRequires:	pkgconfig(Qt5Core)
BuildRequires:	pkgconfig(Qt5Network)
BuildRequires:	pkgconfig(Qt5Test)
BuildRequires:	pkgconfig(bzip2)
BuildRequires:	pkgconfig(liblzma)
BuildRequires:	pkgconfig(zlib)
BuildRequires:	pkgconfig(libzstd)
# For QCH format docs
BuildRequires: qt5-assistant
BuildRequires: doxygen

%description
The KDE Frameworks 5 archiving library.

KArchive can read and decompress all common archive formats.

%package -n %{libname}
Summary: The KDE Frameworks 5 archiving library
Group: System/Libraries

%description -n %{libname}
The KDE Frameworks 5 archiving library.

KArchive can read and decompress all common archive formats.

%package -n %{devname}
Summary: Development files for %{name}
Group: Development/C
Requires: %{libname} = %{EVRD}

%description -n %{devname}
Development files (Headers etc.) for %{name}.

%package -n %{name}-devel-docs
Summary: Developer documentation for %{name} for use with Qt Assistant
Group: Documentation
Suggests: %{devname} = %{EVRD}

%description -n %{name}-devel-docs
Developer documentation for %{name} for use with Qt Assistant

%prep
%setup -q
%cmake_kde5

%build
%ninja -C build

%install
# Doxygen exits 0 when qhelpgenerator fails, and with QUIET the
# message is only in the doxygen warn log. Surface it before install.
if [ ! -f build/src/KF5Archive.qch ]; then
	echo "QCH missing after build"
	find build \( -name '*.qch' -o -name '*.qhp' -o -name '*ECMQchDoxygen.config.log' \) -print
	echo "===== doxygen warn log ====="
	cat build/src/KF5Archive_ECMQchDoxygen.config.log || true
	echo "===== qch settings ====="
	grep -E '^(GENERATE_QHP|QCH_FILE|QHG_LOCATION|QHP_NAMESPACE|HTML_OUTPUT|OUTPUT_DIRECTORY|CLANG_ASSISTED_PARSING) ' build/src/KF5Archive_ECMQchDoxygen.config || true
	qhp=$(find build -name index.qhp -print -quit)
	if [ -n "$qhp" ]; then
		echo "===== rerun qhelpgenerator on $qhp ====="
		/usr/lib64/qt5/bin/qhelpgenerator "$qhp" -o build/src/KF5Archive.qch || echo "qhelpgenerator exit $?"
		ls -l build/src/KF5Archive.qch || true
	fi
	exit 1
fi
%ninja_install -C build
%find_lang karchive5_qt --with-qt --all-name

%files -n %{libname} -f karchive5_qt.lang
%{_libdir}/*.so.%{major}
%{_libdir}/*.so.%{version}
%{_datadir}/qlogging-categories5/karchive.categories
%{_datadir}/qlogging-categories5/karchive.renamecategories

%files -n %{devname}
%{_includedir}/*
%{_libdir}/*.so
%{_libdir}/qt5/mkspecs
%{_libdir}/cmake/KF5Archive

%files -n %{name}-devel-docs
%{_docdir}/qt5/*.{tags,qch}
