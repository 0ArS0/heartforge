// Le uma copia local do mundo (region/ e entities/) e resume cada chunk. So le; nao escreve no mundo.
// uso: java Varre.java <pasta do mundo> <pasta de saida> [linhas] [postos.tsv]
// postos.tsv (opcional): x y z dos blocos que alguem pos com a mao; em visitados.jsonl sai o que ainda esta la (campo p)
// Saida:
//   todos.tsv     x z salvo(s) InhabitedTime completo(0/1) chao altura   um por chunk existente (InhabitedTime -1 = ilegivel)
//   natural.tsv   estrutura|- faixa:bloco h0 h1 ... h16      o que nasce sozinho: so chunks em que ninguem parou. hN = chunks com
//                 2^N a 2^(N+1)-1 daquele bloco; faixa c = a flor da terra e acima, s = bem abaixo do chao
//   visitados.jsonl  um por chunk visitado ou ilegivel: blocos (quantos), blocos com dados, estruturas que o tocam
//   seres.jsonl   criaturas e objetos que interessam (dono, nome, posto por alguem), de qualquer chunk
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.zip.*;

public class Varre {
    static final Map<String, int[]> natural = new ConcurrentHashMap<>();                               // em quantos chunks, por potencia de 2 da quantidade
    static final Map<String, AtomicInteger> estrN = new ConcurrentHashMap<>();
    static final Map<String, AtomicInteger> seresN = new ConcurrentHashMap<>();
    /** Menos que isto (30 s) de gente por perto e nada posto a mao: so passaram. Conta como terra virgem, e traz junto o que os mods antigos do mundo geravam. */
    static final int PASSOU = 600;
    static final Map<Long, List<int[]>> postos = new HashMap<>();
    static long chave(int x, int z) { return ((long) x << 32) ^ (z & 0xffffffffL); }
    static PrintWriter todos, vis, seres;
    static final AtomicInteger ruins = new AtomicInteger(), feitos = new AtomicInteger();

    // ---- NBT: compound = HashMap, lista = ArrayList, long[]/int[]/byte[], String, Number
    static Object val(DataInputStream in, int t) throws IOException {
        switch (t) {
            case 1: return in.readByte();
            case 2: return in.readShort();
            case 3: return in.readInt();
            case 4: return in.readLong();
            case 5: return in.readFloat();
            case 6: return in.readDouble();
            case 7: { byte[] b = new byte[in.readInt()]; in.readFully(b); return b; }
            case 8: return in.readUTF();
            case 9: { int k = in.readByte(), n = in.readInt(); ArrayList<Object> l = new ArrayList<>(Math.max(0, n)); for (int i = 0; i < n; i++) l.add(val(in, k)); return l; }
            case 10: { HashMap<String, Object> m = new HashMap<>(); int k; while ((k = in.readByte()) != 0) { String s = in.readUTF(); m.put(s, val(in, k)); } return m; }
            case 11: { int[] a = new int[in.readInt()]; for (int i = 0; i < a.length; i++) a[i] = in.readInt(); return a; }
            case 12: { int n = in.readInt(); byte[] b = new byte[n * 8]; in.readFully(b); long[] a = new long[n]; java.nio.ByteBuffer.wrap(b).asLongBuffer().get(a); return a; }
            default: throw new IOException("tag " + t);
        }
    }

    @SuppressWarnings("unchecked")
    static Map<String, Object> mapa(Object o) { return o instanceof Map ? (Map<String, Object>) o : Map.of(); }
    static List<?> lista(Object o) { return o instanceof List ? (List<?>) o : List.of(); }
    static long num(Object o) { return o instanceof Number n ? n.longValue() : 0; }

    static Map<String, Object> ler(byte[] reg, int loc) throws Exception {
        int off = (loc >>> 8) * 4096;
        java.nio.ByteBuffer bb = java.nio.ByteBuffer.wrap(reg);
        int len = bb.getInt(off), type = reg[off + 4] & 255;
        if ((type & 128) != 0) throw new IOException("externo");
        InputStream in = new ByteArrayInputStream(reg, off + 5, len - 1);
        if (type == 1) in = new GZIPInputStream(in); else if (type == 2) in = new InflaterInputStream(in, new Inflater(), 8192); else if (type != 3) throw new IOException("compressao " + type);
        DataInputStream d = new DataInputStream(new ByteArrayInputStream(in.readAllBytes()));
        d.readByte(); d.readUTF();
        return mapa(val(d, 10));
    }

    static String js(Object o) {
        if (o instanceof Map<?, ?> m) { StringJoiner j = new StringJoiner(",", "{", "}"); m.forEach((k, v) -> j.add(js(k) + ":" + js(v))); return j.toString(); }
        if (o instanceof Collection<?> c) { StringJoiner j = new StringJoiner(",", "[", "]"); c.forEach(v -> j.add(js(v))); return j.toString(); }
        if (o instanceof Number || o instanceof Boolean) return o.toString();
        StringBuilder b = new StringBuilder("\"");
        for (char c : String.valueOf(o).toCharArray()) { if (c == '"' || c == '\\') b.append('\\').append(c); else if (c < 32) b.append(' '); else b.append(c); }
        return b.append('"').toString();
    }

    static void chunk(int cx, int cz, long ts, Map<String, Object> t) {
        long inh = num(t.get("InhabitedTime"));
        String st = String.valueOf(t.get("Status"));
        boolean full = st.endsWith("full");
        linha(todos, cx + "\t" + cz + "\t" + ts + "\t" + inh + "\t" + (full ? 1 : 0) + "\t" + (full ? topo(t) : "-\t0"));
        if (!full && inh == 0) return;
        TreeSet<String> refs = new TreeSet<>();
        Map<String, Object> s = mapa(t.get("structures"));
        mapa(s.get("References")).forEach((k, v) -> { if (v instanceof long[] a && a.length > 0) refs.add(k); });
        mapa(s.get("starts")).forEach((k, v) -> { if (!"INVALID".equals(mapa(v).get("id"))) refs.add(k); });
        List<int[]> mao = postos.getOrDefault(chave(cx, cz), List.of());
        boolean conta = inh >= PASSOU || !mao.isEmpty();
        Map<String, Integer> pos = new TreeMap<>();
        int chao = chao(t);
        Map<String, int[]> blocos = new TreeMap<>();                                                   // quantos, menor e maior altura de secao
        for (Object so : lista(t.get("sections"))) {
            Map<String, Object> sec = mapa(so), bs = mapa(sec.get("block_states"));
            List<?> pal = lista(bs.get("palette"));
            int y = (int) num(sec.get("Y")), n = pal.size();
            int[] q = new int[n];
            {
                long[] a = (long[]) bs.get("data");
                if (a == null || n <= 1) { if (n > 0) q[0] = 4096; }
                else {
                    int bits = Math.max(4, 32 - Integer.numberOfLeadingZeros(n - 1)), per = 64 / bits, mask = (1 << bits) - 1;
                    for (int i = 0; i < 4096; i++) { int v = (int) (a[i / per] >>> (i % per) * bits) & mask; if (v < n) q[v]++; }
                }
            }
            for (int[] m : mao) if (m[1] >> 4 == y && n > 0) {
                int v = 0, i = (m[1] & 15) * 256 + (m[2] & 15) * 16 + (m[0] & 15);
                if (bs.get("data") instanceof long[] a && n > 1) { int bits = Math.max(4, 32 - Integer.numberOfLeadingZeros(n - 1)), per = 64 / bits; v = (int) (a[i / per] >>> (i % per) * bits) & (1 << bits) - 1; }
                if (v < n) pos.merge(String.valueOf(mapa(pal.get(v)).get("Name")), 1, Integer::sum);
            }
            for (int i = 0; i < n; i++) {
                if (q[i] == 0) continue;
                String b = (y * 16 + 15 < chao - 8 ? "s:" : "c:") + String.valueOf(mapa(pal.get(i)).get("Name"));
                int[] r = blocos.computeIfAbsent(b, k -> new int[]{0, 99, -99});
                r[0] += q[i]; r[1] = Math.min(r[1], y); r[2] = Math.max(r[2], y);
            }
        }
        if (!conta) {                                                                                  // ninguem esteve aqui: tudo isto nasceu sozinho
            Map<String, Integer> tem = new HashMap<>();
            blocos.forEach((b, q) -> tem.put(b, q[0]));
            for (Object o : lista(t.get("block_entities"))) tem.merge("be:" + mapa(o).get("id") + (mapa(o).containsKey("LootTable") ? "+" : ""), 1, Integer::sum);
            for (String e : refs.isEmpty() ? List.of("-") : refs) {
                estrN.computeIfAbsent(e, k -> new AtomicInteger()).incrementAndGet();
                tem.forEach((b, q) -> { int[] h = natural.computeIfAbsent(e + "\t" + b, k -> new int[17]); synchronized (h) { h[Math.min(16, 31 - Integer.numberOfLeadingZeros(q))]++; } });
            }
            return;
        }
        List<Object> be = new ArrayList<>();
        for (Object o : lista(t.get("block_entities"))) {
            Map<String, Object> m = mapa(o);
            int itens = lista(m.get("Items")).size();
            be.add(List.of(String.valueOf(m.get("id")), num(m.get("x")), num(m.get("y")), num(m.get("z")), m.containsKey("LootTable") ? 1 : 0, itens, new TreeSet<>(m.keySet()).toString()));
        }
        Map<String, Object> bl = new LinkedHashMap<>();
        blocos.forEach((k, v) -> bl.put(k, List.of(v[0], v[1], v[2])));
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("x", cx); out.put("z", cz); out.put("t", ts); out.put("i", inh); out.put("f", full ? 1 : 0); out.put("e", refs); out.put("b", bl); out.put("be", be); out.put("p", pos);
        linha(vis, js(out));
    }

    /** A coluna mais baixa do chunk a ceu aberto: o que esta bem abaixo dela esta debaixo da terra. */
    static int chao(Map<String, Object> t) {
        if (!(mapa(t.get("Heightmaps")).get("WORLD_SURFACE") instanceof long[] h) || h.length == 0) return -999;
        int per = (256 + h.length - 1) / h.length, bits = 64 / per, m = 9999;
        for (int i = 0; i < 256; i++) m = Math.min(m, (int) (h[i / per] >>> (i % per) * bits) & (1 << bits) - 1);
        return m + (int) num(t.get("yPos")) * 16;
    }

    /** O bloco do alto na coluna do meio, e a altura dele: e o que o mapa pinta. */
    static String topo(Map<String, Object> t) {
        if (!(mapa(t.get("Heightmaps")).get("WORLD_SURFACE") instanceof long[] h) || h.length == 0) return "-\t0";
        int per = (256 + h.length - 1) / h.length, bits = 64 / per, i = 8 * 16 + 8, y = (int) (h[i / per] >>> (i % per) * bits) & (1 << bits) - 1;
        y += (int) num(t.get("yPos")) * 16 - 1;
        for (Object so : lista(t.get("sections"))) {
            Map<String, Object> sec = mapa(so), bs = mapa(sec.get("block_states"));
            if ((int) num(sec.get("Y")) != y >> 4) continue;
            List<?> pal = lista(bs.get("palette"));
            int v = 0;
            if (bs.get("data") instanceof long[] a && pal.size() > 1) { int b = Math.max(4, 32 - Integer.numberOfLeadingZeros(pal.size() - 1)), p = 64 / b, k = (y & 15) * 256 + i; v = (int) (a[k / p] >>> (k % p) * b) & (1 << b) - 1; }
            return v < pal.size() ? mapa(pal.get(v)).get("Name") + "\t" + y : "-\t" + y;
        }
        return "-\t" + y;
    }

    static final Set<String> SINAIS = Set.of("Owner", "OwnerUUID", "Tame", "CustomName", "leash", "Leash", "SaddleItem", "Saddle", "Bred", "ForcedAge", "FromBucket", "owner", "Trusted", "Tamed", "IsTamed", "tamed", "SableSubLevel");
    static void ser(int cx, int cz, Map<String, Object> m) {
        String id = String.valueOf(m.get("id"));
        seresN.computeIfAbsent(id, k -> new AtomicInteger()).incrementAndGet();
        List<String> sin = new ArrayList<>();
        for (String k : m.keySet()) if (SINAIS.contains(k)) { Object v = m.get(k); if (v instanceof Number n && n.longValue() == 0) continue; sin.add(k + (v instanceof int[] a && a.length == 4 ? String.format("=%08x%08x%08x%08x", a[0], a[1], a[2], a[3]) : v instanceof String w && k.toLowerCase().contains("owner") ? "=" + w.replace("-", "") : "")); }
        boolean coisa = id.substring(id.indexOf(":") + 1).matches(".*(frame|painting|armor_stand|contraption|minecart|boat|raft|statue|mannequin|dummy|seat|glue|package|corpse|grave|balloon|plane|ship|cart|wagon).*");
        List<?> p = lista(m.get("Pos"));
        if (!sin.isEmpty() || coisa) linha(seres, js(List.of(cx, cz, id, p.stream().map(v -> (Object) ((Number) v).intValue()).toList(), sin)));
        for (Object o : lista(m.get("Passengers"))) ser(cx, cz, mapa(o));
    }

    static void linha(PrintWriter w, String s) { synchronized (w) { w.print(s); w.print('\n'); } }

    static void arquivo(Path f, boolean ent) {
        String[] n = f.getFileName().toString().split("\\.");
        int rx = Integer.parseInt(n[1]), rz = Integer.parseInt(n[2]);
        try {
            byte[] r = Files.readAllBytes(f);
            if (r.length < 8192) return;
            java.nio.ByteBuffer bb = java.nio.ByteBuffer.wrap(r);
            for (int i = 0; i < 1024; i++) {
                int loc = bb.getInt(i * 4);
                if (loc == 0) continue;
                int cx = rx * 32 + (i & 31), cz = rz * 32 + (i >> 5);
                long ts = bb.getInt(4096 + i * 4) & 0xffffffffL;
                try {
                    Map<String, Object> t = ler(r, loc);
                    if (ent) for (Object o : lista(t.get("Entities"))) ser(cx, cz, mapa(o)); else chunk(cx, cz, ts, t);
                } catch (Throwable e) { ruins.incrementAndGet(); if (!ent) linha(todos, cx + "\t" + cz + "\t" + ts + "\t-1\t0\t-\t0"); System.err.println("ilegivel " + f.getFileName() + " " + cx + " " + cz + " " + e); }
            }
        } catch (Throwable e) { System.err.println("ARQUIVO " + f + " " + e); ruins.incrementAndGet(); }
        if (feitos.incrementAndGet() % 200 == 0) System.out.println(feitos + " arquivos");
    }

    public static void main(String[] a) throws Exception {
        Path w = Path.of(a[0]), o = Path.of(a[1]);
        Files.createDirectories(o);
        todos = new PrintWriter(Files.newBufferedWriter(o.resolve("todos.tsv"))); vis = new PrintWriter(Files.newBufferedWriter(o.resolve("visitados.jsonl"))); seres = new PrintWriter(Files.newBufferedWriter(o.resolve("seres.jsonl")));
        if (a.length > 3) for (String l : Files.readAllLines(Path.of(a[3]))) { String[] p = l.split("\t"); int[] q = {Integer.parseInt(p[0]), Integer.parseInt(p[1]), Integer.parseInt(p[2])}; postos.computeIfAbsent(chave(q[0] >> 4, q[2] >> 4), k -> new ArrayList<>()).add(q); }
        ExecutorService ex = Executors.newFixedThreadPool(a.length > 2 ? Integer.parseInt(a[2]) : 4);
        for (String d : new String[]{"region", "entities"}) try (var s = Files.list(w.resolve(d))) { s.filter(p -> p.toString().endsWith(".mca")).forEach(p -> ex.submit(() -> arquivo(p, d.equals("entities")))); }
        ex.shutdown(); ex.awaitTermination(6, TimeUnit.HOURS);
        todos.close(); vis.close(); seres.close();
        try (PrintWriter p = new PrintWriter(Files.newBufferedWriter(o.resolve("natural.tsv")))) {
            estrN.forEach((k, v) -> p.print(k + "\t#chunks\t" + v + "\n"));
            natural.forEach((k, v) -> { StringJoiner q = new StringJoiner("\t"); for (int x : v) q.add("" + x); p.print(k + "\t" + q + "\n"); });
            seresN.forEach((k, v) -> p.print("ser\t" + k + "\t" + v + "\n"));
        }
        System.out.println("FIM " + feitos + " arquivos, " + ruins + " ilegiveis");
    }
}
