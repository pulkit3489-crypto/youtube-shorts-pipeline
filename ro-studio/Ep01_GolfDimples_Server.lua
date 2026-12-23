-- Place inside ServerScriptService as a Script in Ro-Studio (Android 16 / Xiaomi lightweight scene)
-- Episode 1 Companion Blockout: "The Dented Golf Ball" (starring Pip)
local Lighting = game:GetService("Lighting")
Lighting.ClockTime = 9.5
Lighting.Brightness = 2.4
Lighting.Ambient = Color3.fromRGB(95, 88, 138) -- soft violet shadows
Lighting.OutdoorAmbient = Color3.fromRGB(115, 112, 165)

local root = workspace:FindFirstChild("Ep01_GolfDimples")
if root then root:Destroy() end
root = Instance.new("Folder")
root.Name = "Ep01_GolfDimples"
root.Parent = workspace

local function part(name, size, pos, color, material, shape)
    local p = Instance.new("Part")
    p.Name = name
    p.Size = size
    p.Position = pos
    p.Anchored = true
    p.Color = color
    p.Material = material or Enum.Material.SmoothPlastic
    if shape then p.Shape = shape end
    p.Parent = root
    return p
end

-- Set A: Golf Tee Box (x = 0)
part("FairwayGround", Vector3.new(80, 1, 80), Vector3.new(0, -0.5, 0), Color3.fromRGB(72, 146, 68), Enum.Material.Grass)
part("TeePad", Vector3.new(10, 0.3, 10), Vector3.new(0, 0.15, 0), Color3.fromRGB(92, 172, 78), Enum.Material.Grass)
part("GolfTee", Vector3.new(0.25, 0.9, 0.25), Vector3.new(2, 0.75, -1), Color3.fromRGB(220, 185, 128), Enum.Material.Wood, Enum.PartType.Cylinder)
local ball = part("HeroGolfBall", Vector3.new(1.2, 1.2, 1.2), Vector3.new(2, 1.6, -1), Color3.fromRGB(248, 246, 240), Enum.Material.SmoothPlastic, Enum.PartType.Ball)

-- Simple Pip blockout marker (Deep teal jacket + burnt-amber beanie hero marker)
part("PipBody", Vector3.new(1.8, 2.8, 1.0), Vector3.new(-1, 1.7, -1), Color3.fromRGB(29, 78, 95), Enum.Material.Fabric)
part("PipHead", Vector3.new(2.0, 1.8, 1.8), Vector3.new(-1, 4.1, -1), Color3.fromRGB(252, 249, 244), Enum.Material.SmoothPlastic, Enum.PartType.Ball)
part("PipBeanie", Vector3.new(2.15, 1.0, 1.95), Vector3.new(-1, 4.9, -1), Color3.fromRGB(224, 109, 34), Enum.Material.Fabric)

-- Set B: Wind Tunnel Test Bench (x = 40)
part("TunnelFloor", Vector3.new(24, 1, 16), Vector3.new(40, -0.5, 0), Color3.fromRGB(36, 32, 68), Enum.Material.Metal)
part("TunnelBall", Vector3.new(1.6, 1.6, 1.6), Vector3.new(40, 3.2, 0), Color3.fromRGB(248, 246, 240), Enum.Material.SmoothPlastic, Enum.PartType.Ball)
local ring = part("IntakeGlowRing", Vector3.new(0.6, 6, 6), Vector3.new(33, 3.2, 0), Color3.fromRGB(70, 220, 255), Enum.Material.Neon, Enum.PartType.Cylinder)
ring.Orientation = Vector3.new(0, 0, 90)

-- Set C: Workshop Trophy Shelf + Ep 02 F1 Plank Tease (x = 80)
part("Workbench", Vector3.new(12, 2.4, 5), Vector3.new(80, 1.2, 0), Color3.fromRGB(115, 74, 42), Enum.Material.WoodPlanks)
part("TrophyGolfBall", Vector3.new(0.9, 0.9, 0.9), Vector3.new(79, 2.85, 0), Color3.fromRGB(248, 246, 240), Enum.Material.SmoothPlastic, Enum.PartType.Ball)
part("Ep02_F1Plank", Vector3.new(4.5, 0.25, 1.2), Vector3.new(82.5, 2.55, 0), Color3.fromRGB(162, 118, 68), Enum.Material.Wood)

print("Ep01_GolfDimples blockout ready. Test in 1 Player mode!")
