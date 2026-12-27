# Model kit format
Files: public/assets/<pack>.json + <pack>.bin. Packs: `people` (skinned), `kit` (static).
JSON: { "meshes": { name: { "v": byteOffset, "nv": count, "i": byteOffset, "ni": count, "min":[x,y,z], "max":[x,y,z], "skin": bool, "joints": [[x,y,z] x17] (skinned only), "h": height } } }
Per mesh, vertex block at byte offset v, arrays one after another, each 4-byte aligned:
  position  Uint16 x3 (+1 pad = 4 x Uint16), 0..65535 maps to min..max
  normal    Int8 x4   (xyz /127, w 0)
  color     Uint8 x4  (sRGB albedo with ambient occlusion multiplied in; a = 255)
  mat       Uint8 x4  (roughness, metalness, emissive, tint mask) /255. Tint mask 1 = multiply by the instance tint; paint those areas light gray.
  if skin:  joints Uint8 x4, weights Uint8 x4 (sum 255)
Index block: Uint16 (nv < 65536).
Axes: three.js, Y up, meters, origin at the ground center of the object. Faces +Z.
Bones (17): 0 hips 1 spine 2 chest 3 neck 4 head 5 armL 6 foreL 7 handL 8 armR 9 foreR 10 handR 11 thighL 12 shinL 13 footL 14 thighR 15 shinR 16 footR
