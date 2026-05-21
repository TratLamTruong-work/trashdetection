import mongoose from "mongoose";

const pointTransactionSchema = new mongoose.Schema(
  {
    userId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: "User",
      required: true,
    },
    qrCodeId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: "QRCode",
    },
    itemId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: "DefaultItem",
    },
    type: {
      type: String,
      enum: ["earn", "spend"],
      required: true,
    },
    method: {
      type: String,
      enum: ["qr_scan", "redeem"],
      required: true,
    },
    points: {
      type: Number,
      required: true,
    },
    prevPoint: {
      type: Number,
      required: true,
    },
    currentPoint: {
      type: Number,
      required: true,
    },
    status: {
      type: String,
      default: "completed",
    },
  },
  {
    timestamps: true,
  }
);

export default mongoose.model("PointTransaction", pointTransactionSchema);