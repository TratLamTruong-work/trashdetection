import mongoose from "mongoose";
import dotenv from "dotenv";
import DefaultItem from "../schemas/defaultItem.js";
import { connectDB } from "../lib/connectDB.js";

dotenv.config();

const defaultItems = [
  {
    name: "Cộng 3 điểm rèn luyện",
    pointToTrade: 50,
    imageUrl: "https://res.cloudinary.com/demo/image/upload/v1/voucher_10k.jpg",
  },
  {
    name: "Cộng 1 điểm rèn luyện",
    pointToTrade: 5,
    imageUrl: "https://res.cloudinary.com/demo/image/upload/v1/voucher_10k.jpg",
  },
  {
    name: "Cộng 2 điểm rèn luyện",
    pointToTrade: 100,
    imageUrl: "https://res.cloudinary.com/demo/image/upload/v1/voucher_20k.jpg",
  },
  {
    name: "Cộng 5 điểm rèn luyện",
    pointToTrade: 250,
    imageUrl: "https://res.cloudinary.com/demo/image/upload/v1/voucher_50k.jpg",
  },
  {
    name: "Cộng 4 điểm rèn luyện",
    pointToTrade: 500,
    imageUrl: "https://res.cloudinary.com/demo/image/upload/v1/voucher_100k.jpg",
  },
  {
    name: "Cộng 3 điểm rèn luyện",
    pointToTrade: 150,
    imageUrl: "https://res.cloudinary.com/demo/image/upload/v1/eco_bag.jpg",
  },
  {
    name: "Cộng 6 điểm rèn luyện",
    pointToTrade: 300,
    imageUrl: "https://res.cloudinary.com/demo/image/upload/v1/thermal_cup.jpg",
  },
  {
    name: "Cộng 4 điểm rèn luyện",
    pointToTrade: 200,
    imageUrl: "https://res.cloudinary.com/demo/image/upload/v1/metal_straws.jpg",
  },
  {
    name: "Cộng 7 điểm rèn luyện",
    pointToTrade: 350,
    imageUrl: "https://res.cloudinary.com/demo/image/upload/v1/glass_lunchbox.jpg",
  },
];

const seedDefaultItems = async () => {
  try {
    await connectDB();

    console.log("Đang xóa dữ liệu phần thưởng cũ...");
    await DefaultItem.deleteMany({});

    console.log("Đang thêm dữ liệu phần thưởng mới...");
    const items = await DefaultItem.insertMany(defaultItems);

    console.log(`Đã seed thành công ${items.length} phần thưởng!`);
    console.log("Danh sách phần thưởng:");
    items.forEach((item, index) => {
      console.log(`${index + 1}. ${item.name} - ${item.pointToTrade} điểm`);
    });

    process.exit(0);
  } catch (error) {
    console.error("Lỗi khi seed dữ liệu:", error);
    process.exit(1);
  }
};

seedDefaultItems();
