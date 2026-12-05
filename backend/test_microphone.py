import sounddevice as sd

print("\nAvailable audio devices:\n")

print(sd.query_devices())

print("\nDefault microphone:")

device = sd.query_devices(kind="input")

print(device)

print("\nMicrophone is accessible!")