@triton.jit
def vector_add(x, y, out, BS: tl.constexpr): {
  pid = tl.program_id(0);
  offs = pid * BS + tl.arange(0, BS);
  tl.store(out + offs, tl.load(x + offs) + tl.load(y + offs));
}

