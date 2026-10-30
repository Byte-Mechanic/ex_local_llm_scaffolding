# Copyright (c) 2026 Byte-Mechanic
# SPDX-License-Identifier: MIT

"""Default plugin "Bash" for agent

This module is imported by the Tools class automatically. It gives the agent
the ability to execute basic bash commands, and certain python code within a
'bwrap' sandboxed environment.

"""

from pathlib import Path
import subprocess
import logging
from local_llm_scaffolding.llama.interface import LlamaInterface

logger = logging.getLogger(__name__)
logger.info(f'Logger "{logger.name}" Initiated.')

sandbox_dir = Path('/home/reggie/llm_workspace')
return_limit = 30000

BWRAP_PREFIX = [
    'bwrap',
    '--ro-bind', '/usr', '/usr',
    '--ro-bind', '/bin', '/bin',
    '--ro-bind', '/lib', '/lib',
    '--ro-bind', '/lib64', '/lib64',
    '--ro-bind', '/etc/ld.so.cache', '/etc/ld.so.cache',
    '--ro-bind', '/home', '/home', #Optional
    '--proc', '/proc',
    '--dev', '/dev',
    '--tmpfs', '/tmp',
    '--bind', str(sandbox_dir), str(sandbox_dir),
    '--unshare-net',
    '--unshare-pid',
    '--unshare-ipc',
    '--unshare-uts',
    '--chdir', str(sandbox_dir),
    '--die-with-parent',
    '--',
]

def run(llama_interface: LlamaInterface, commands: str) -> str:
    logger.info(f'Bash tool attempting execution with the command '
                f'([{commands}])')
    try:
        result = subprocess.run(BWRAP_PREFIX+['/usr/bin/sh', '-c', commands], 
                                stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, 
                                stderr=subprocess.STDOUT,
                                cwd=sandbox_dir,
                                shell=False, 
                                text=True,
                                timeout=300)
    except subprocess.TimeoutExpired:
        result = ('ERROR: Your command took too long (over 5 minutes) to'
                  ' execute. Please revise and limit the scope of your '
                  'work so that your commands dont take so long to execute.')
        return result

    result = result.stdout
    if len(result) > return_limit:
        result = (f'{result[:return_limit]}\n\n\nThis bash result has '
                  f'been tuncated due to it being over 30,000 characters.'
                  f' Try limiting your scope, printing more concisely, or '
                  f'grabbing peices of a file at a time.')
    logger.info(f'Bash Execution Result:\n{result}')
    return result
    
