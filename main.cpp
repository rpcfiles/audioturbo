#include <windows.h>
#include <string>
#include <shellapi.h>

int APIENTRY WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, LPSTR lpCmdLine, int nCmdShow) {
    // Retrieve the directory where audioturbo.exe resides
    wchar_t buffer[MAX_PATH];
    GetModuleFileNameW(NULL, buffer, MAX_PATH);
    std::wstring exe_path(buffer);
    std::wstring::size_type pos = exe_path.find_last_of(L"\\/");
    std::wstring dir = exe_path.substr(0, pos);

    // Parse command line arguments properly, stripping the executable name (argv[0])
    int argc;
    LPWSTR* argv = CommandLineToArgvW(GetCommandLineW(), &argc);

    std::wstring audio_args = L"";
    if (argv && argc > 1) {
        for (int i = 1; i < argc; ++i) {
            audio_args += L" \"" + std::wstring(argv[i]) + L"\"";
        }
    }
    if (argv) {
        LocalFree(argv);
    }

    // Construct command to run audioturbo.pyw silently in the background with the audio file
    std::wstring pyw_path = dir + L"\\audioturbo.pyw";
    std::wstring full_cmd = L"pythonw.exe \"" + pyw_path + L"\"" + audio_args;

    STARTUPINFOW si = { sizeof(STARTUPINFOW) };
    si.dwFlags = STARTF_USESHOWWINDOW;
    si.wShowWindow = SW_HIDE; // Run completely headless

    PROCESS_INFORMATION pi;
    if (CreateProcessW(NULL, &full_cmd[0], NULL, NULL, FALSE, 0, NULL, dir.c_str(), &si, &pi)) {
        CloseHandle(pi.hProcess);
        CloseHandle(pi.hThread);
    }

    return 0;
}