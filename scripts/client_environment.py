def isolated_environment(parent):
    runtime = {'PATH', 'SystemRoot', 'SYSTEMROOT', 'COMSPEC', 'PATHEXT', 'WINDIR', 'TMPDIR', 'TMP', 'TEMP', 'LANG', 'LC_ALL'}
    return {key: value for key, value in parent.items() if key in runtime}
