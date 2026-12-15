# Copyright 2026 Overte contributors.
# SPDX-License-Identifier: Apache-2.0
"""Find a complete JDK for device-free Android tests on Linux."""
import os
from pathlib import Path
import shutil


def prepare_host_jdk(jvm_dir=Path('/usr/lib/jvm')):
    """Keep working tool paths, including the Pico owner's explicit JDK."""
    tools = ('java', 'javac')
    if all(shutil.which(tool) for tool in tools):
        return

    # The isolated runner mounts /usr but does not expose /etc/alternatives.
    # setup-java's tool-cache link resolves into /usr/lib/jvm on Ubuntu.
    homes = [Path(os.environ['JAVA_HOME'])] if os.environ.get('JAVA_HOME') else []
    homes.extend(sorted(jvm_dir.glob('temurin-21-jdk*')))
    for home in homes:
        binaries = home / 'bin'
        if all(shutil.which(str(binaries / tool)) for tool in tools):
            os.environ['JAVA_HOME'] = str(home)
            os.environ['PATH'] = str(binaries) + os.pathsep + os.environ.get('PATH', os.defpath)
            return
    # Leave missing-tool reporting to the caller, including --list and --skip-missing.
