// Five-column modular lettering. Contours share edges so the illuminated strokes hold at small sizes.
const cells:Record<string,string>={
 A:'0e11111f111111',B:'1e11111e11111e',C:'0f10101010100f',D:'1e11111111111e',E:'1f10101e10101f',F:'1f10101e101010',G:'0f10101711110f',H:'1111111f111111',
 I:'0e04040404040e',J:'0702020212120c',K:'11121418141211',L:'1010101010101f',M:'111b1515111111',N:'11191513111111',O:'0e11111111110e',P:'1e11111e101010',
 Q:'0e11111115120d',R:'1e11111e141211',S:'0f10100e01011e',T:'1f040404040404',U:'1111111111110e',V:'11111111110a04',W:'1111111515150a',X:'11110a040a1111',Y:'11110a04040404',Z:'1f01020408101f',
 '0':'0e11131519110e','1':'040c040404040e','2':'0e11010204081f','3':'1e01010601011e','4':'02060a121f0202','5':'1f101e0101011e','6':'0e10101e11110e','7':'1f010204080808','8':'0e11110e11110e','9':'0e11110f01010e',
 ' ':'00000000000000','-':'0000001f000000','!':'04040404040004','?':'0e110102040004',"'":'04040800000000',':':'00040000040000','+':'0004041f040400','.':'00000000000c0c',
 '<':'01020408040201','>':'10080402040810','/':'01010204081010','♪':'07050704041c1c','♫':'0f0909091b1b00'};

export function validatePixelText(text: string) {
  for (const char of text.toUpperCase()) {
    if (!cells[char]) throw Error('Unsupported pixel character: ' + char);
  }
}

export function glyph(char: string) {
  const hex = cells[char];
  if (!hex) throw Error('Unsupported pixel character: ' + char);
  let path = '';
  for (let y = 0; y < 7; y++) {
    const row = parseInt(hex.slice(2 * y, 2 * y + 2), 16);
    for (let x = 0; x < 5; x++) {
      if (row & (16 >> x)) path += 'M' + x + ' ' + y + 'h1v1h-1Z';
    }
  }
  return path;
}
