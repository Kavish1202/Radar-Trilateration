#include <HardwareSerial.h>

HardwareSerial RadarSerial(1);  
const char* radar_id = "[R1]";  

const uint8_t radarCommand[] = {0x58, 0x30, 0x00, 0x88, 0x00};

uint16_t le16(const uint8_t* data) {
  return data[0] | (data[1] << 8);
}
int16_t le16_signed(const uint8_t* data) {
  return (int16_t)(data[0] | (data[1] << 8));
}
uint16_t le16_frame(const uint8_t* data) {
  return data[0] | (data[1] << 8);
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  RadarSerial.begin(921600, SERIAL_8N1, D0, D1);
  delay(500);
  Serial.println("ESP32 Radar reader started.");
}

void loop() {
  RadarSerial.write(radarCommand, sizeof(radarCommand));
  delay(50);

  uint8_t buffer[64] = {0};
  size_t len = 0;
  unsigned long startTime = millis();

  while (millis() - startTime < 100) {
    while (RadarSerial.available() && len < sizeof(buffer)) {
      buffer[len++] = RadarSerial.read();
      startTime = millis();
    }
  }

  if (len < 25) {
    Serial.println("No data received.");
    delay(100);
    return;
  }

  if (buffer[0] != 0x59 || buffer[1] != 0x30) {
    Serial.println("Invalid frame header.");
    delay(100);
    return;
  }

  uint8_t is_detected = buffer[3];              // 1 = object detected
  uint16_t range_val = le16(&buffer[5]);        // mm
  int16_t angle_val = le16_signed(&buffer[7]);  // degrees
  uint8_t rb_conf = buffer[17];                 // range confidence
  uint8_t angle_conf = buffer[18];              // angle confidence
  uint16_t frame_idx = le16_frame(&buffer[23]); // 2-byte frame index

  // Only motion (based on is_detected = 1)
  if (is_detected != 1) return;
  if (rb_conf < 12 || angle_conf < 8) return;

  Serial.print(radar_id);
  Serial.print(" Range: ");
  Serial.print(range_val);
  Serial.print(" mm, Angle: ");
  Serial.print(angle_val);
  Serial.print("°, RangeConf: ");
  Serial.print(rb_conf);
  Serial.print(", AngleConf: ");
  Serial.print(angle_conf);
  Serial.print(", Frame: ");
  Serial.println(frame_idx);

  delay(100);
}




// #include <HardwareSerial.h>

// HardwareSerial RadarSerial(1);  
// const uint8_t radarCommand[] = {0x58, 0x30, 0x00, 0x88, 0x00};

// void setup() {
//   Serial.begin(115200);
//   delay(1000);
//   RadarSerial.begin(921600, SERIAL_8N1, D0, D1);
//   delay(500);
//   Serial.println("ESP32 Radar reader started.");
// }

// void loop() {
//   RadarSerial.write(radarCommand, sizeof(radarCommand));
//   delay(50);

//   uint8_t buffer[64] = {0};
//   size_t len = 0;
//   unsigned long startTime = millis();

//   while (millis() - startTime < 100) {
//     while (RadarSerial.available() && len < sizeof(buffer)) {
//       buffer[len++] = RadarSerial.read();
//       startTime = millis();
//     }
//   }

//   if (len == 0) {
//     Serial.println("No data received.");
//   } else {
//     Serial.print("Raw bytes [");
//     Serial.print(len);
//     Serial.println("]:");
//     for (size_t i = 0; i < len; i++) {
//       Serial.print("0x");
//       if (buffer[i] < 0x10) Serial.print("0");
//       Serial.print(buffer[i], HEX);
//       Serial.print(" ");
//     }
//     Serial.println();
//   }

//   delay(100);
// }
