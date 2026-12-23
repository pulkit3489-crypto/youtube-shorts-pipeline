-- Place inside StarterPlayerScripts as a LocalScript in Ro-Studio
-- Episode 1 Companion Camera Cuts (1 Player mode, lightweight for Android 16 / Xiaomi)
local TweenService = game:GetService("TweenService")
local camera = workspace.CurrentCamera
camera.CameraType = Enum.CameraType.Scriptable

local shots = {
    -- S1 Hook (golf tee box)
    { dur = 2.6, startPos = Vector3.new(5, 2.4, 8), startLook = Vector3.new(0.6, 1.9, -1), endPos = Vector3.new(3.5, 2.0, 5.5), endLook = Vector3.new(1.5, 1.7, -1) },
    -- S2 Ridicule (Pip close-up)
    { dur = 2.1, startPos = Vector3.new(-3.2, 4.2, 5.8), startLook = Vector3.new(-1, 3.8, -1), endPos = Vector3.new(-2.2, 4.0, 4.2), endLook = Vector3.new(-1, 3.9, -1) },
    -- S3-S4 Proof (wind tunnel)
    { dur = 5.6, startPos = Vector3.new(40, 4.2, 11), startLook = Vector3.new(40, 3.2, 0), endPos = Vector3.new(41, 3.8, 7.5), endLook = Vector3.new(40.2, 3.2, 0) },
    -- S5 Closer + Ep 02 F1 Plank tease
    { dur = 2.8, startPos = Vector3.new(78, 4.0, 7.5), startLook = Vector3.new(80.5, 2.8, 0), endPos = Vector3.new(81.8, 3.4, 5.0), endLook = Vector3.new(82.0, 2.6, 0) },
}

task.wait(1)
for _, s in ipairs(shots) do
    local t0 = os.clock()
    while os.clock() - t0 < s.dur do
        local u = math.clamp((os.clock() - t0) / s.dur, 0, 1)
        local p = s.startPos:Lerp(s.endPos, u)
        local l = s.startLook:Lerp(s.endLook, u)
        camera.CFrame = CFrame.lookAt(p, l)
        task.wait()
    end
end
