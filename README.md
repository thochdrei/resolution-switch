# resolution-switch

Switch your main monitor between two resolutions with one key, without the black screen. Made for playing stretched, for example 1440x1080 on a 1920x1080 monitor.

| Key | Action |
| --- | --- |
| F9 | Switch between 1920x1080 and 1440x1080 |
| Shift + F9 | Quit |

## Why there is no black screen

Normally a new resolution also changes the signal the monitor receives. The monitor has to sync again and stays black for a moment. This script always sends the monitor its native signal and changes only the size of the desktop. The graphics card stretches the picture to fill the screen.

If the monitor is not getting its native signal when the script starts, the screen goes black once while that is corrected.

## Setup

You need Windows 10 or 11 and [Python 3](https://www.python.org/downloads/). There are no other dependencies.

1. Download [`resolution_switch.pyw`](resolution_switch.pyw).
2. Open it with Python by double-clicking it. If Windows does not know the file type, run this in the folder of the file:

   ```powershell
   pythonw resolution_switch.pyw
   ```

3. Press F9. There is no window, the script waits in the background.

To start it with Windows, press Win + R, enter `shell:startup` and put a shortcut to the script in that folder. If double-clicking does not work, use `pythonw.exe "C:\path\to\resolution_switch.pyw"` as the target of the shortcut.

## Change the resolutions or the key

Edit these lines at the top of the script, then restart it:

```python
NATIVE = (1920, 1080)
OTHER = (1440, 1080)
KEY = 0x78  # F9
```

`NATIVE` must be the native resolution of your monitor. The codes for other keys are in the [Microsoft list](https://learn.microsoft.com/windows/win32/inputdev/virtual-key-codes).

## Good to know

- While the script is running, other programs do not receive F9.
- Games should run in borderless or windowed mode. A game in exclusive fullscreen controls the resolution itself. You hear a beep if a switch fails.
- Black bars instead of a stretched picture? Set scaling to full screen and let the GPU do it in your graphics driver, for example in the NVIDIA Control Panel under "Adjust desktop size and position".
- The script only changes Windows display settings and does not touch any game. Whether a game allows stretched resolutions is up to its own rules.
- So far it has been tested on one Windows 11 PC.

## License

[MIT](LICENSE)
